"""Parsea el HTML de Normas PBA a artículos. Estrategia: tags → líneas (un <p> = una línea);
una línea que ARRANCA con 'ARTÍCULO N' abre artículo (las menciones inline quedan adentro)."""
import re
from dataclasses import dataclass, field
from html import unescape

# Sufijos ordinales latinos del CF real, de MÁS LARGO a MÁS CORTO (evita match parcial:
# "duodecies" no debe partir como "decies", ni "septies" como "ter"). quinquies admite
# la forma con tilde del CF real ("quinqués") y sin tilde. _RE_ART mantiene re.I.
_RE_ART = re.compile(
    r"^ART[ÍI]CULO\s+(\d+)\s*(?:°|º)?\s*"
    r"(duodecies|undecies|decies|nonies|octies|septies|sexies|quinqu(?:ies|és|es)|qu[aá]ter|ter|bis)?"
    r"\s*\.?", re.I)
_RE_SEGUN = re.compile(r"\(Texto según (Ley \d+)\)", re.I)
# Case-SENSITIVE a propósito (sin re.I): en el CF real los headings estructurales
# van centrados y EN MAYÚSCULAS ("LIBRO PRIMERO", "TÍTULO I", "CAPÍTULO I", "ANEXO").
# Exigir mayúsculas evita que una línea del CUERPO en titlecase ("Título de propiedad…",
# "Anexo…") se confunda con heading y se descarte (o, peor, dispare el break del ANEXO).
# Las clases [ÍI]/I quedan solo en mayúscula. _RE_ART y _RE_SEGUN SÍ mantienen re.I.
_RE_LIBRO = re.compile(r"^LIBRO\s")
_RE_TITULO = re.compile(r"^T[ÍI]TULO\s")
_RE_CAP = re.compile(r"^CAP[ÍI]TULO\s")
_RE_ANEXO = re.compile(r"^ANEXO\b")


@dataclass
class Articulo:
    numero: str                 # "157" | "184 bis"
    texto: str = ""
    libro: str = ""
    titulo: str = ""
    capitulo: str = ""
    texto_segun: str = ""
    lineas: list = field(default_factory=list, repr=False)

    @property
    def slug(self) -> str:
        partes = self.numero.split()
        base = f"art-{int(partes[0]):04d}"
        # Normalizá la tilde del sufijo ("quinqués" → "quinques") para un slug/filename ASCII.
        sufijos = [p.replace("é", "e").replace("á", "a") for p in partes[1:]]
        return base + ("-" + "-".join(sufijos) if sufijos else "")


def _a_lineas(html: str) -> list[str]:
    html = re.sub(r"(?is)</p\s*>|<br\s*/?>", "\n", html)
    txt = unescape(re.sub(r"<[^>]+>", "", html))
    return [l.strip() for l in txt.splitlines() if l.strip()]


def parsear(html: str) -> list["Articulo"]:
    arts: list[Articulo] = []
    actual: Articulo | None = None
    libro = titulo = capitulo = ""
    for linea in _a_lineas(html):
        if _RE_ANEXO.match(linea) and arts:
            break  # SOLO un anexo-tabla TRAILING (tras >=1 artículo) corta. El CF real
            # es el "ANEXO I" del Texto Ordenado (Res. 39/11): su "ANEXO I" de CABECERA
            # va antes del art. 1 y NO debe cortar (con `and arts` no dispara ahí).
        if _RE_LIBRO.match(linea):
            libro, titulo, capitulo = linea, "", ""
            continue
        if _RE_TITULO.match(linea):
            titulo, capitulo = linea, ""
            continue
        if _RE_CAP.match(linea):
            capitulo = linea
            continue
        m = _RE_ART.match(linea)
        if m:
            numero = m.group(1) + (f" {m.group(2).lower()}" if m.group(2) else "")
            cuerpo = linea[m.end():].strip()
            seg = _RE_SEGUN.search(cuerpo)
            actual = Articulo(numero=numero, libro=libro, titulo=titulo, capitulo=capitulo,
                              texto_segun=seg.group(1) if seg else "", lineas=[cuerpo])
            arts.append(actual)
        elif actual is not None:
            actual.lineas.append(linea)
    for a in arts:
        a.texto = "\n".join(a.lineas).strip()
    return arts
