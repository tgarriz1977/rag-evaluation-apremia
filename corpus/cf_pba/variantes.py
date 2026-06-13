"""Emite las variantes de corpus. El header '### ARTÍCULO n.' es el ancla común a las 3 variantes."""
import re
from pathlib import Path

from .parsear import Articulo


def _header(a: Articulo) -> str:
    jerarquia = " · ".join(x for x in (a.libro, a.titulo, a.capitulo) if x)
    segun = f" (Texto según {a.texto_segun})" if a.texto_segun else ""
    return f"### ARTÍCULO {a.numero}. — {jerarquia}{segun}"


def _md(a: Articulo) -> str:
    return f"{_header(a)}\n\n{a.texto}\n"


def _slug_cap(a: Articulo) -> str:
    crudo = f"{a.libro} {a.titulo} {a.capitulo}".strip().lower()
    return re.sub(r"[^a-z0-9]+", "-", crudo).strip("-") or "sin-capitulo"


def emitir_variantes(arts: list[Articulo], base: Path) -> None:
    pa = base / "por-articulo"; pa.mkdir(parents=True, exist_ok=True)
    for a in arts:
        (pa / f"{a.slug}.md").write_text(_md(a), encoding="utf-8")

    pc = base / "por-capitulo"; pc.mkdir(parents=True, exist_ok=True)
    grupos: dict[str, list[Articulo]] = {}
    for a in arts:
        grupos.setdefault(_slug_cap(a), []).append(a)
    for slug, grupo in grupos.items():
        (pc / f"{slug}.md").write_text("\n".join(_md(a) for a in grupo), encoding="utf-8")

    du = base / "doc-unico"; du.mkdir(parents=True, exist_ok=True)
    (du / "codigo-fiscal.md").write_text("\n".join(_md(a) for a in arts), encoding="utf-8")
