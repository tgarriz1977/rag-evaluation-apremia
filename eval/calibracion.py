"""Calibración del piso de score CF (Plan 2). Módulo PURO: estrategias de abstención +
métricas + barrido, sin red ni LLM. Unidad de análisis = artículos distintos (duplicados
colapsados al mejor score). Ver docs/superpowers/specs/2026-06-15-plan2-piso-score-calibracion-design.md."""
import math
import statistics


def dedup_arts(hits: list[dict]) -> tuple[list[dict], int]:
    """hits: [{articulo, score, es_positivo, derogado}] (crudos, posibles duplicados del mismo artículo).
    Colapsa a artículos distintos (mejor score), ordena desc. Devuelve (arts, n_duplicados)."""
    mejor: dict[str, dict] = {}
    con_art = 0
    for h in hits:
        na = h.get("articulo")
        if not na:
            continue
        con_art += 1
        if na not in mejor or h["score"] > mejor[na]["score"]:
            mejor[na] = {"articulo": na, "score": float(h["score"]),
                         "es_positivo": bool(h.get("es_positivo", False)),
                         "derogado": bool(h.get("derogado", False))}
    arts = sorted(mejor.values(), key=lambda a: a["score"], reverse=True)
    return arts, con_art - len(mejor)
