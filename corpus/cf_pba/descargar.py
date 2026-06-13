"""Descarga el texto actualizado del CF PBA (Ley 10.397) vía la ficha ESTABLE de Normas PBA.
La URL del documento es un hash que puede rotar: SIEMPRE resolver desde la ficha.

Nota (probe 2026-06-13): la ficha real lista 3 links a /documentos/ (PDF original,
HTML "texto actualizado", HTML "fundamentos"). El ancla de interés tiene la forma
``<a ... href="/documentos/<hash>.html"><i>...</i><span>Ver texto actualizado</span></a>``
es decir, el texto "texto actualizado" aparece DESPUÉS del href pero separado por
un tag ``<i>``. Por eso _RE_LINK matchea el ancla completa (tempered-greedy, re.S)
en vez de exigir el texto inmediatamente pegado al ``>``. La fecha real es
"Última actualizacion: 02/06/2026 11:06" (sin tilde en "actualizacion" y con hora
al final, que el regex descarta)."""
import re
from pathlib import Path

import httpx
import yaml

FICHA_URL = "https://normas.gba.gob.ar/ar-b/ley/1986/10397/6417"
RAW_DIR = Path(__file__).resolve().parents[2] / "datasets" / "codigo-fiscal" / "raw"
# Matchea el <a ...> cuyo href .html va seguido (en cualquier parte del ancla, aun
# cruzando tags como <i>) por el texto "texto actualizado". Tolera atributos extra
# (class/title/target/aria-label) antes del href. re.S para cruzar saltos de línea.
_RE_LINK = re.compile(
    r'href="(/documentos/[^"]+\.html)"(?:(?!</a>).)*?texto actualizado',
    re.I | re.S,
)
# "Última actualizacion: 02/06/2026 11:06" -> captura DD/MM/YYYY (descarta la hora).
_RE_FECHA = re.compile(r"ltima actualizaci\w+:?\s*([\d/]{8,10})", re.I)


def resolver_texto_actualizado(ficha_url: str = FICHA_URL) -> tuple[str, str]:
    r = httpx.get(ficha_url, timeout=60, follow_redirects=True)
    r.raise_for_status()
    m = _RE_LINK.search(r.text)
    if not m:
        raise RuntimeError("ficha sin link a 'texto actualizado' — ¿cambió el HTML de Normas PBA?")
    f = _RE_FECHA.search(r.text)
    base = str(httpx.URL(ficha_url).copy_with(path="", query=None)).rstrip("/")
    return base + m.group(1), (f.group(1) if f else "desconocida")


def descargar(ficha_url: str = FICHA_URL, raw_dir: Path = RAW_DIR) -> Path:
    url, fecha = resolver_texto_actualizado(ficha_url)
    r = httpx.get(url, timeout=120, follow_redirects=True)
    r.raise_for_status()
    raw_dir.mkdir(parents=True, exist_ok=True)
    out = raw_dir / "cf_texto_actualizado.html"
    out.write_text(r.text, encoding="utf-8")
    (raw_dir / "metadata.yaml").write_text(yaml.safe_dump({
        "fuente_ficha": ficha_url, "documento_url": url,
        "ultima_actualizacion_ficha": fecha, "bytes": len(r.text.encode("utf-8")),
    }, allow_unicode=True), encoding="utf-8")
    return out
