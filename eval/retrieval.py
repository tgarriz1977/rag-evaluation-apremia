"""Métricas determinísticas de retrieval por nº de artículo (ADR-003). Sin LLM, sin RAGAS.
Atribución de chunk→artículos: metadata 'articulo' (variante por-articulo) ∪ headers '### ARTÍCULO n.'
del texto (variantes gruesas). Un chunk sin header ni metadata NO es atribuible — limitación medida,
no bug: si Apremia no puede citar el artículo, el grounding vale menos."""
import math
import re

_RE_HEADER = re.compile(
    r"^#{1,6}\s*ART[ÍI]CULO\s+(\d+(?:\s+(?:bis|ter|qu[aá]ter|quinqu(?:ies|és|es)|sexies|septies|"
    r"octies|nonies|decies|undecies|duodecies))?)", re.I | re.M)

_TILDES = str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU")


def normalizar(articulo: str) -> str:
    a = articulo.strip().lower().rstrip(".").replace("°", "").replace("º", "").strip()
    a = a.translate(_TILDES)                 # quita tildes antes de juntar palabras con guiones
    return re.sub(r"\s+", "-", a)


def articulos_de_chunk(chunk: dict) -> set[str]:
    arts = set()
    if chunk.get("articulo"):
        arts.add(normalizar(chunk["articulo"]))
    arts |= {normalizar(m) for m in _RE_HEADER.findall(chunk.get("text", ""))}
    return arts


def score_pregunta(esperados: list[str], chunks: list[dict], ks: tuple = (1, 3, 5)) -> dict:
    """chunks viene ORDENADO por rank (mejor primero). esperados==[] => caso trampa."""
    por_rank = [articulos_de_chunk(c) for c in chunks]
    out: dict[str, float] = {}
    if not esperados:  # trampa: solo el score máximo devuelto; recall/MRR indefinidos
        out["trampa_max_score"] = max((c.get("score") or 0.0) for c in chunks) if chunks else 0.0
        for k in ks:
            out[f"recall_at_{k}"] = math.nan
            out[f"precision_at_{k}"] = math.nan
        out["mrr"] = math.nan
        return out
    exp = {normalizar(e) for e in esperados}
    for k in ks:
        top = set().union(*por_rank[:k]) if por_rank[:k] else set()
        out[f"recall_at_{k}"] = len(exp & top) / len(exp)
        out[f"precision_at_{k}"] = (
            sum(1 for arts in por_rank[:k] if arts & exp) / k if por_rank[:k] else 0.0)
    out["mrr"] = next((1.0 / (i + 1) for i, arts in enumerate(por_rank) if arts & exp), 0.0)
    return out


def agregar(filas: list[dict]) -> dict:
    """Promedia cada métrica sobre valores FINITOS (las trampas no contaminan recall/MRR)."""
    out: dict[str, float] = {}
    claves = {k for f in filas for k in f}
    for k in claves:
        vals = [f[k] for f in filas if k in f and isinstance(f[k], (int, float)) and math.isfinite(f[k])]
        if vals:
            out[k] = sum(vals) / len(vals)
    return out
