"""Runner de calibración del piso de score CF (Plan 2). Dump vivo (reusa GenericTarget.retrieve)
con checkpoint per-query + análisis offline. El módulo puro está en eval/calibracion.py."""
import argparse
import asyncio
import json
from pathlib import Path

from .dataset import DATASETS_DIR, cargar_escenario
from .retrieval import articulos_de_chunk, normalizar
from .targets.generic_target import GenericTarget
from . import calibracion as cal

ESCENARIO = "codigo-fiscal"


def _query_ids_dumpeadas(path: Path) -> set:
    if not path.exists():
        return set()
    return {json.loads(line)["query_id"] for line in path.read_text().splitlines() if line.strip()}


async def dump_scores(target, out_path: Path, k: int = 10, escenario: str = ESCENARIO) -> None:
    """Dump vivo: por cada golden query, /retrieve k hits → una fila JSONL por (hit, artículo).
    Append + checkpoint per-query_id (un fallo a mitad reanuda salteando lo ya dumpeado)."""
    esc = cargar_escenario(escenario)
    preguntas = [p for p in esc.preguntas if p.tipo == "retrieval"]
    ya = _query_ids_dumpeadas(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for p in preguntas:
        if p.id in ya:
            print(f"[skip] {p.id} (ya dumpeada)")
            continue
        r = await target.retrieve(p.pregunta, k=k)
        if r.error:
            raise RuntimeError(f"retrieve falló para {p.id}: {r.error}")
        exp = {normalizar(e) for e in (p.articulos_esperados or [])}
        with out_path.open("a", encoding="utf-8") as f:
            for rank, ch in enumerate(r.retrieved_meta, start=1):
                arts = sorted(articulos_de_chunk(ch)) or [None]
                for na in arts:
                    f.write(json.dumps({
                        "query_id": p.id, "tema": p.tema,
                        "es_trampa": not p.articulos_esperados,
                        "rank": rank, "articulo": na,
                        "score": float(ch.get("score") or 0.0),
                        "derogado": bool(ch.get("derogado", False)),
                        "es_positivo": (na in exp) if na else False,
                    }, ensure_ascii=False) + "\n")
        print(f"[ok] {p.id} ({len(r.retrieved_meta)} hits)")


def cargar_queries(dump_path: Path) -> list[dict]:
    """Carga el dump, agrupa por query_id y dedupea a artículos distintos (vía calibracion.dedup_arts)."""
    por_q: dict[str, dict] = {}
    for line in dump_path.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        q = por_q.setdefault(r["query_id"], {"id": r["query_id"], "tema": r["tema"],
                                             "es_trampa": r["es_trampa"], "hits": []})
        q["hits"].append(r)
    queries = []
    for q in por_q.values():
        arts, n_dup = cal.dedup_arts(q["hits"])
        queries.append({"id": q["id"], "tema": q["tema"], "es_trampa": q["es_trampa"],
                        "arts": arts, "n_dup": n_dup})
    return queries


def analizar(dump_path: Path, out_dir: Path) -> dict:
    """Barre las 3 estrategias sobre el dump, elige punto de operación por estrategia, aplica el
    caveat gate y escribe curvas.md. Devuelve {puntos, viables}."""
    queries = cargar_queries(dump_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    n_ef = sum(1 for q in queries if not q["es_trampa"])
    n_tr = sum(1 for q in queries if q["es_trampa"])
    n_dup_q = sum(1 for q in queries if q["n_dup"] > 0)
    L = ["# Curvas de calibración — piso de score CF (Plan 2)\n",
         f"Queries: {len(queries)} ({n_ef} efectivas + {n_tr} trampa). "
         f"Con artículos duplicados en top-10: {n_dup_q}.\n"]
    puntos = {}
    for nombre in ("piso", "gap", "znorm"):
        filas = cal.barrer(queries, nombre)
        puntos[nombre] = cal.punto_operacion(filas)
        L += [f"\n## {nombre}\n", "| param | recall@10_post | fuga_q | fuga_art | ruido |",
              "|---|---|---|---|---|"]
        for f in filas:
            L.append(f"| {f['param']} | {f['recall_at_10_post']:.3f} | {f['fuga_trampa_q']} | "
                     f"{f['fuga_trampa_art']} | {f['ruido_in_corpus']:.2f} |")
    viables = cal.caveat_gate(puntos)
    L.append("\n## Punto de operación\n")
    for nombre, p in puntos.items():
        if p:
            L.append(f"- **{nombre}**: param={p['param']} → recall={p['recall_at_10_post']:.3f}, "
                     f"fuga={p['fuga_trampa_q']}/{n_tr}, ruido={p['ruido_in_corpus']:.2f}")
            tema = cal.desglose_tema(queries, cal.ESTRATEGIAS[nombre], p["param"])
            perdidos = sorted(t for t, v in tema.items() if v < 1.0)
            if perdidos:
                L.append(f"  - temas con recall<1: {', '.join(perdidos)}")
        else:
            L.append(f"- **{nombre}**: ningún punto con recall ≥ 0.90")
    if viables:
        g = min(viables.items(), key=lambda kv: (kv[1]["fuga_trampa_q"], kv[1]["ruido_in_corpus"]))
        L.append(f"\n**Ganadora**: {g[0]} (param={g[1]['param']}, fuga={g[1]['fuga_trampa_q']}/{n_tr}, "
                 f"ruido={g[1]['ruido_in_corpus']:.2f}).")
    else:
        L.append("\n**Veredicto**: abstención por score insuficiente (ninguna estrategia logra "
                 "recall ≥ 0.90 con fuga ≤ 2/6) → fallback: reranker (infra) o capa del agente.")
    (out_dir / "curvas.md").write_text("\n".join(L), encoding="utf-8")
    return {"puntos": puntos, "viables": viables}


def main() -> None:
    ap = argparse.ArgumentParser(description="Calibración del piso de score CF (Plan 2)")
    ap.add_argument("--base-url", default="http://localhost:8000",
                    help="service vivo via port-forward (langchain-langchain-poc 8000:8000)")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--dump-only", action="store_true", help="solo el dump vivo, sin análisis")
    ap.add_argument("--analyze-only", action="store_true", help="solo análisis del dump existente")
    args = ap.parse_args()
    out_dir = DATASETS_DIR / ESCENARIO / "calibracion"
    dump_path = out_dir / "dump_scores.jsonl"
    if not args.analyze_only:
        target = GenericTarget(name="LangChain-CF", base_url=args.base_url, modes=["retrieve"])
        asyncio.run(dump_scores(target, dump_path, k=args.k))
    if not args.dump_only:
        res = analizar(dump_path, out_dir)
        print(f"Curvas → {out_dir / 'curvas.md'}")
        print("Viables:", {k: v["param"] for k, v in res["viables"].items()} or "ninguna (fallback)")


if __name__ == "__main__":
    main()
