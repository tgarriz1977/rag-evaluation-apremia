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


def piso(arts: list[dict], tau: float) -> list[dict]:
    """Piso plano: retener score >= τ; abstención si ninguno."""
    return [a for a in arts if a["score"] >= tau]


def gap(arts: list[dict], margen: float) -> list[dict]:
    """Gap-abstención: margen<=0 = sin-filtro (ancla, devuelve todo). Para margen>0: si top1-top2
    < margen abstener toda la query; si no retener score >= top1-margen.
    top1/top2 = mejores DOS artículos distintos (arts ya viene ordenado desc)."""
    if not arts:
        return []
    if margen <= 0:
        return list(arts)
    top1 = arts[0]["score"]
    top2 = arts[1]["score"] if len(arts) > 1 else float("-inf")
    if top1 - top2 < margen:
        return []
    return [a for a in arts if a["score"] >= top1 - margen]


def znorm(arts: list[dict], z_star: float) -> list[dict]:
    """Normalización per-query: z_i=(score-μ)/σ sobre los artículos distintos; retener z_i >= z*.
    σ==0 (o 1 artículo) -> z=0 -> solo pasa si z* <= 0 (el baseline z*=-inf devuelve todo)."""
    if not arts:
        return []
    scores = [a["score"] for a in arts]
    mu = statistics.fmean(scores)
    sigma = statistics.pstdev(scores)
    zs = [0.0] * len(arts) if sigma == 0 else [(s - mu) / sigma for s in scores]
    return [a for a, z in zip(arts, zs) if z >= z_star]


ESTRATEGIAS = {"piso": piso, "gap": gap, "znorm": znorm}

PARAMS = {
    "piso": lambda: [0.0] + [round(0.40 + 0.005 * i, 3) for i in range(41)],   # 0, 0.400..0.600
    "gap": lambda: [round(0.005 * i, 3) for i in range(21)],                    # 0.000..0.100
    "znorm": lambda: [float("-inf")] + [round(0.1 * i, 1) for i in range(26)],  # -inf, 0.0..2.5
}


def metricas_punto(queries: list[dict], estrategia, param) -> dict:
    """Un pase: recall_at_10_post (efectivas con >=1 positivo tras filtro / efectivas),
    fuga_trampa (q=trampas con >=1 art, art=total arts), ruido_in_corpus (promedio de arts
    in-corpus NO-esperados sobre las efectivas)."""
    rec_ok = rec_tot = ruido_tot = fuga_q = fuga_art = 0
    for q in queries:
        ret = estrategia(q["arts"], param)
        if q["es_trampa"]:
            if ret:
                fuga_q += 1
                fuga_art += len(ret)
        else:
            rec_tot += 1
            if any(a["es_positivo"] for a in ret):
                rec_ok += 1
            ruido_tot += sum(1 for a in ret if not a["es_positivo"])
    return {
        "recall_at_10_post": rec_ok / rec_tot if rec_tot else math.nan,
        "fuga_trampa_q": fuga_q,
        "fuga_trampa_art": fuga_art,
        "ruido_in_corpus": ruido_tot / rec_tot if rec_tot else math.nan,
    }


def desglose_tema(queries: list[dict], estrategia, param) -> dict:
    """recall_at_10_post desagregado por tema (solo efectivas)."""
    por_tema: dict[str, list[int]] = {}
    for q in queries:
        if q["es_trampa"]:
            continue
        ret = estrategia(q["arts"], param)
        ok = 1 if any(a["es_positivo"] for a in ret) else 0
        por_tema.setdefault(q["tema"], []).append(ok)
    return {t: sum(v) / len(v) for t, v in por_tema.items()}


def barrer(queries: list[dict], nombre: str) -> list[dict]:
    """Curva de una estrategia: una fila (param + métricas) por cada valor del barrido."""
    fn = ESTRATEGIAS[nombre]
    return [{"estrategia": nombre, "param": p, **metricas_punto(queries, fn, p)}
            for p in PARAMS[nombre]()]


def punto_operacion(filas: list[dict], recall_target: float = 0.90) -> dict | None:
    """De una curva, el punto con recall >= target y mínima fuga (desempate por ruido). None si ninguno."""
    cands = [f for f in filas if f["recall_at_10_post"] >= recall_target]
    if not cands:
        return None
    return min(cands, key=lambda f: (f["fuga_trampa_q"], f["ruido_in_corpus"]))


def caveat_gate(puntos: dict, fuga_max_q: int = 2) -> dict:
    """Estrategias viables = las con punto de operación y fuga <= fuga_max_q. Vacío -> veredicto-fallback."""
    return {k: v for k, v in puntos.items() if v and v["fuga_trampa_q"] <= fuga_max_q}
