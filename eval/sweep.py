"""Sweep runner standalone (ADR-003): barre la matriz de configs SIN LLM en el medio.
Secuencial a propósito (el 4B compartido es el cuello de botella). Checkpoint por config_id.
NO toca runner.py: orquesta directo GenericTarget + eval.retrieval."""
import argparse
import asyncio
import hashlib
import json
import time
from itertools import product
from pathlib import Path

import httpx
import yaml

from .dataset import DATASETS_DIR, cargar_escenario
from .retrieval import agregar, score_pregunta
from .targets.generic_target import GenericTarget


def expandir(dims: dict) -> list[dict]:
    keys = list(dims)
    cfgs = [dict(zip(keys, v)) for v in product(*(dims[k] for k in keys))]
    cfgs.sort(key=lambda c: (str(c.get("corpus_variant", "")), c.get("chunk_size", 0),
                             c.get("chunk_overlap", 0), c.get("k", 0)))
    return cfgs


def config_id(cfg: dict) -> str:
    return hashlib.sha1(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:10]


async def _http_poc(base_url: str, accion: str, files: list[Path] | None = None,
                    chunk_size: int | None = None, chunk_overlap: int | None = None) -> None:
    """Operaciones de preparación contra el PoC. Aislado en una función para testear/mockear."""
    async with httpx.AsyncClient(timeout=1800) as client:
        if accion == "clear":
            (await client.delete(f"{base_url}/inputs")).raise_for_status()
        elif accion == "upload":
            for f in files:
                resp = await client.post(f"{base_url}/ingest",
                                         files={"file": (f.name, f.read_bytes())})
                resp.raise_for_status()
        elif accion == "reindex":
            resp = await client.post(f"{base_url}/reindex",
                                     json={"chunk_size": chunk_size, "chunk_overlap": chunk_overlap})
            resp.raise_for_status()


def _load_done(path: Path) -> set:
    return set(json.loads(path.read_text())) if path.exists() else set()


def _mark_done(path: Path, cid: str) -> None:
    done = _load_done(path); done.add(cid)
    path.write_text(json.dumps(sorted(done)))


async def correr_sweep(spec_path: Path, target=None, max_configs: int | None = None,
                       dry_run: bool = False) -> None:
    spec = yaml.safe_load(Path(spec_path).read_text())
    escenario = cargar_escenario(spec["escenario"])
    preguntas = [p for p in escenario.preguntas if p.tipo == "retrieval"]
    if target is None:
        cfg_global = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text())
        t = cfg_global["targets"][spec["target"]]
        target = GenericTarget(name=t["name"], base_url=t["base_url"], modes=t["modes"],
                               ingest_endpoint=t.get("ingest_endpoint", "/ingest"),
                               reindex_endpoint=t.get("reindex_endpoint", "/reindex"),
                               query_endpoint=t.get("query_endpoint", "/query"),
                               retrieve_endpoint=t.get("retrieve_endpoint", "/retrieve"))
    base_url = getattr(target, "base_url", "")
    corpus_dir = DATASETS_DIR / spec["escenario"] / "corpus"
    out_dir = DATASETS_DIR / spec["escenario"] / "sweeps" / spec.get("nombre", Path(spec_path).stem)
    out_dir.mkdir(parents=True, exist_ok=True)
    cp = out_dir / ".checkpoint.json"
    done = _load_done(cp)
    ks = tuple(spec.get("ks", [1, 3, 5]))
    estado = {"variant": None, "chunks": None}

    configs = expandir(spec["dimensiones"])[: max_configs or None]
    for cfg in configs:
        cid = config_id(cfg)
        if cid in done:
            continue
        if dry_run:
            print(f"[dry-run] {cid} {cfg}")
            continue
        if cfg.get("corpus_variant") != estado["variant"]:
            files = sorted((corpus_dir / cfg["corpus_variant"]).glob("*.md"))
            await _http_poc(base_url, "clear")
            await _http_poc(base_url, "upload", files=files)
            estado["variant"], estado["chunks"] = cfg.get("corpus_variant"), None
        chunks_key = (cfg.get("chunk_size"), cfg.get("chunk_overlap"))
        if chunks_key != estado["chunks"]:
            await _http_poc(base_url, "reindex",
                            chunk_size=cfg.get("chunk_size"), chunk_overlap=cfg.get("chunk_overlap"))
            estado["chunks"] = chunks_key
        inicio = time.monotonic()
        filas, errores = [], 0
        for p in preguntas:
            r = await target.retrieve(p.pregunta, k=cfg.get("k", 5))
            if r.error:
                errores += 1
                continue
            filas.append(score_pregunta(p.articulos_esperados or [], r.retrieved_meta, ks=ks))
        if errores:
            raise RuntimeError(f"config {cid}: {errores}/{len(preguntas)} retrieves fallaron — "
                               f"arreglar y relanzar (resume desde checkpoint)")
        linea = {"config_id": cid, "config": cfg, "metricas": agregar(filas),
                 "n_preguntas": len(filas), "duracion_s": round(time.monotonic() - inicio, 1)}
        with (out_dir / "resultados.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(linea, ensure_ascii=False) + "\n")
        _mark_done(cp, cid)
        print(f"[ok] {cid} recall@5={linea['metricas'].get('recall_at_5', float('nan')):.3f} "
              f"mrr={linea['metricas'].get('mrr', float('nan')):.3f}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Sweep runner retrieval (ADR-003)")
    ap.add_argument("spec", help="path a sweeps/<nombre>.yaml")
    ap.add_argument("--max-configs", type=int, default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    asyncio.run(correr_sweep(Path(args.spec), max_configs=args.max_configs, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
