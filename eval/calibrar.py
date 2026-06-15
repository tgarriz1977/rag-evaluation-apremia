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
    return {json.loads(l)["query_id"] for l in path.read_text().splitlines() if l.strip()}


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
    for l in dump_path.read_text().splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        q = por_q.setdefault(r["query_id"], {"id": r["query_id"], "tema": r["tema"],
                                             "es_trampa": r["es_trampa"], "hits": []})
        q["hits"].append(r)
    queries = []
    for q in por_q.values():
        arts, n_dup = cal.dedup_arts(q["hits"])
        queries.append({"id": q["id"], "tema": q["tema"], "es_trampa": q["es_trampa"],
                        "arts": arts, "n_dup": n_dup})
    return queries
