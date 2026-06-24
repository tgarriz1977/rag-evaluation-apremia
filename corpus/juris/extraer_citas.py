#!/usr/bin/env python3
"""Extractor de citas de jurisprudencia de las sentencias de apremio (paso 2 del spike juris, EXP-005).

Lee las 51 sentencias (docx + pdf), extrae citas CANONICAS (CSJN por Fallos T:P; SCBA por causa-ID),
normaliza, deduplica, rankea por frecuencia y rutea acordadas fuera del corpus de jurisprudencia.

Extraccion robusta:
- docx: concatena los nodos <w:t> de document/footnotes/endnotes (evita el run-splitting de Word que
  parte palabras y hace subcontar al regex sobre XML crudo).
- pdf: pdftotext -layout; marca como ESCANEADO si el texto extraido es sospechosamente corto.

Salida: datasets/jurisprudencia/inventario-citas.{csv,md} + resumen por stdout.
Determinista (sin red, sin LLM). El pase de completitud LLM corre aparte y se mergea al inventario.
"""
from __future__ import annotations
import csv, glob, os, re, subprocess, sys, zipfile
from collections import defaultdict

DOCS_DIR = os.path.expanduser("~/ARBA/Rag/rag-evaluation/datasets/evaluacion-inicial/docs")
OUT_DIR = os.path.expanduser("~/ARBA/Rag/rag-evaluation/datasets/jurisprudencia")
SCAN_MIN_CHARS = 600  # menos que esto en un pdf => probable escaneo sin capa de texto

# ---------- extraccion de texto ----------
def docx_text(path: str) -> str:
    parts = []
    try:
        z = zipfile.ZipFile(path)
        for member in ("word/document.xml", "word/footnotes.xml", "word/endnotes.xml"):
            if member not in z.namelist():
                continue
            xml = z.read(member).decode("utf-8", "ignore")
            # separadores de parrafo/tab/salto -> espacio; luego concatenar contenidos de <w:t>
            xml = re.sub(r"</w:p>", "\n", xml)
            xml = re.sub(r"<w:tab/>|<w:br/>", " ", xml)
            for m in re.finditer(r"<w:t\b[^>]*>(.*?)</w:t>", xml, re.S):
                parts.append(m.group(1))
            parts.append("\n")
    except Exception as e:
        print(f"  ! docx ERR {os.path.basename(path)}: {e}", file=sys.stderr)
    txt = "".join(parts)
    # desescapar entidades XML basicas
    for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'")):
        txt = txt.replace(a, b)
    return txt

def pdf_text(path: str) -> str:
    try:
        out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, timeout=120)
        return out.stdout.decode("utf-8", "ignore")
    except Exception as e:
        print(f"  ! pdf ERR {os.path.basename(path)}: {e}", file=sys.stderr)
        return ""

def norm_ws(s: str) -> str:
    return re.sub(r"[ \t]+", " ", s.replace("\xa0", " "))

# ---------- regex de citas ----------
# separador laxo tras "Fallos": admite "Fallos: 326:3899", "Fallos 326:3899", "Fallos, 304:434", "Fallos. 304:434"
RE_FALLOS = re.compile(r"Fallos[\s:,.]*((?:\d{2,3}\s*:\s*\d{1,4}\s*[,;y]?\s*)+)", re.I)
RE_TP = re.compile(r"(\d{2,3})\s*:\s*(\d{1,4})")
# SCBA: prefijo de tipo de causa + numero (con o sin separador de miles)
RE_SCBA = re.compile(r"\b(Ac|Rc|Rp|A|B|C|I|L|P)\.\s*(\d{1,3}(?:\.\d{3})+|\d{3,})\b")
RE_CAUSA_N = re.compile(r"causa\s*(?:n[°ºo]?\.?\s*)?(\d{1,3}(?:\.\d{3})+|\d{3,})", re.I)
LEADING_NAMES = {
    "filcrosa": "Filcrosa (CSJN 326:3899)",
    "rabinovich": "Lazaro Rabinovich (CSJN 198:139)",
    "volkswagen": "Volkswagen c/ Misiones (CSJN 342:1903)",
}

def digits(s: str) -> str:
    return re.sub(r"\D", "", s)

def canon_num(d: str) -> str:
    """digits-only -> con separador de miles: 121754 -> 121.754"""
    if len(d) <= 3:
        return d
    out = []
    while len(d) > 3:
        out.insert(0, d[-3:]); d = d[:-3]
    out.insert(0, d)
    return ".".join(out)

class Entry:
    __slots__ = ("key", "tipo", "tribunal", "canonica", "variantes", "files", "contexto")
    def __init__(self, key, tipo, tribunal, canonica):
        self.key = key; self.tipo = tipo; self.tribunal = tribunal; self.canonica = canonica
        self.variantes = set(); self.files = set(); self.contexto = ""

def ctx(text: str, pos: int, w: int = 110) -> str:
    seg = norm_ws(text[max(0, pos - w): pos + w]).strip()
    return seg

def main():
    files = sorted(glob.glob(os.path.join(DOCS_DIR, "*.docx")) + glob.glob(os.path.join(DOCS_DIR, "*.pdf")))
    print(f"Procesando {len(files)} archivos desde {DOCS_DIR}\n")
    entries: dict[str, Entry] = {}
    scanned = []          # pdfs sospechosos de escaneo
    name_hits = defaultdict(set)
    per_file_counts = {}

    def get(key, tipo, tribunal, canonica):
        if key not in entries:
            entries[key] = Entry(key, tipo, tribunal, canonica)
        return entries[key]

    for path in files:
        base = os.path.basename(path)
        raw = docx_text(path) if path.lower().endswith(".docx") else pdf_text(path)
        text = norm_ws(raw)
        if path.lower().endswith(".pdf") and len(text.strip()) < SCAN_MIN_CHARS:
            scanned.append((base, len(text.strip())))
        n_before = len(entries)
        hits_this = 0

        # CSJN Fallos T:P
        for m in RE_FALLOS.finditer(text):
            for t, p in RE_TP.findall(m.group(1)):
                key = f"csjn:{int(t)}:{int(p)}"
                e = get(key, "CSJN-fallo", "CSJN", f"Fallos {int(t)}:{int(p)}")
                e.variantes.add(m.group(0).strip()[:60]); e.files.add(base); hits_this += 1
                if not e.contexto: e.contexto = ctx(text, m.start())

        # SCBA causa-IDs
        for m in RE_SCBA.finditer(text):
            pref, num = m.group(1), m.group(2)
            d = digits(num)
            is_acordada = (pref == "Ac" and "." not in num and len(d) == 4)
            if is_acordada:
                key = f"acordada:{d}"
                e = get(key, "SCBA-acordada (NO jurisprudencia)", "SCBA", f"Ac. {d}")
            else:
                key = f"scba:{pref}:{d}"
                e = get(key, "SCBA-fallo", "SCBA", f"{pref}. {canon_num(d)}")
            e.variantes.add(m.group(0).strip()); e.files.add(base); hits_this += 1
            if not e.contexto: e.contexto = ctx(text, m.start())

        # "causa n NNN" sin prefijo de letra
        for m in RE_CAUSA_N.finditer(text):
            d = digits(m.group(1))
            if len(d) < 4:  # evita "causa 12" trivial
                continue
            key = f"causa?:{d}"
            e = get(key, "SCBA-fallo(causa s/letra)", "SCBA?", f"causa {canon_num(d)}")
            e.variantes.add(m.group(0).strip()); e.files.add(base); hits_this += 1
            if not e.contexto: e.contexto = ctx(text, m.start())

        # leading cases por nombre
        low = text.lower()
        for name, label in LEADING_NAMES.items():
            if name in low:
                name_hits[label].add(base)

        per_file_counts[base] = hits_this
        print(f"  {base[:60]:<60} {hits_this:>3} citas  ({'docx' if path.endswith('docx') else 'pdf'}, {len(text)} chars)")

    # ---------- merge de causas sin-letra contra lettered por digits-only ----------
    merges = []
    by_digits = defaultdict(list)
    for e in entries.values():
        if e.key.startswith("scba:"):
            by_digits[e.key.split(":")[2]].append(e)
    for e in list(entries.values()):
        if e.key.startswith("causa?:"):
            d = e.key.split(":")[1]
            cand = by_digits.get(d)
            if cand:
                tgt = cand[0]
                tgt.files |= e.files; tgt.variantes |= e.variantes
                if not tgt.contexto: tgt.contexto = e.contexto
                merges.append((e.canonica, tgt.canonica))
                del entries[e.key]

    ranked = sorted(entries.values(), key=lambda e: (-len(e.files), e.tipo, e.canonica))

    # ---------- salidas ----------
    os.makedirs(OUT_DIR, exist_ok=True)
    csv_path = os.path.join(OUT_DIR, "inventario-citas.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cita_canonica", "tipo", "tribunal", "frecuencia_archivos", "variantes", "archivos", "ejemplo_contexto"])
        for e in ranked:
            w.writerow([e.canonica, e.tipo, e.tribunal, len(e.files),
                        " | ".join(sorted(e.variantes))[:300],
                        " ; ".join(sorted(b[:40] for b in e.files)),
                        e.contexto[:280]])

    fallos = [e for e in ranked if e.tipo.startswith(("CSJN", "SCBA-fallo"))]
    acordadas = [e for e in ranked if "acordada" in e.tipo]
    md_path = os.path.join(OUT_DIR, "inventario-citas.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Inventario de citas de jurisprudencia — sentencias de apremio (EXP-005)\n\n")
        f.write(f"Extraido de {len(files)} sentencias ({DOCS_DIR}).\n")
        f.write(f"Determinista (regex canonico). Pendiente: merge del pase de completitud LLM.\n\n")
        f.write(f"- Citas de **fallos** distintas: **{len(fallos)}**\n")
        f.write(f"- Acordadas reglamentarias (RUTEADAS FUERA del corpus de juris): **{len(acordadas)}**\n")
        f.write(f"- PDFs sospechosos de escaneo (sin capa de texto, necesitan OCR): **{len(scanned)}**\n\n")
        f.write("## Fallos rankeados por frecuencia (nº de sentencias que lo citan)\n\n")
        f.write("| # | Cita | Tribunal | Frec. | Variantes | Ejemplo de contexto |\n|---|---|---|:--:|---|---|\n")
        for i, e in enumerate(fallos, 1):
            f.write(f"| {i} | **{e.canonica}** | {e.tribunal} | {len(e.files)} | "
                    f"{' / '.join(sorted(e.variantes))[:60]} | {e.contexto[:140].replace('|','/')} |\n")
        if acordadas:
            f.write("\n## Acordadas (NO jurisprudencia — fuera del corpus)\n\n")
            for e in acordadas:
                f.write(f"- **{e.canonica}** — {len(e.files)} sent. — {e.contexto[:120]}\n")
        if name_hits:
            f.write("\n## Leading cases mencionados por nombre (cobertura del regex a validar)\n\n")
            for label, fs in sorted(name_hits.items(), key=lambda x: -len(x[1])):
                f.write(f"- **{label}** — en {len(fs)} sentencias\n")
        if merges:
            f.write("\n## Merges aplicados (causa s/letra ↔ causa con letra, por digitos)\n\n")
            for a, b in merges:
                f.write(f"- `{a}` → `{b}`\n")
        if scanned:
            f.write("\n## PDFs sin texto extraible (OCR pendiente)\n\n")
            for b, n in scanned:
                f.write(f"- {b} ({n} chars)\n")

    # ---------- resumen stdout ----------
    print("\n" + "=" * 70)
    print(f"FALLOS distintos: {len(fallos)}  |  ACORDADAS (fuera): {len(acordadas)}  |  PDFs escaneados: {len(scanned)}")
    print("\nTOP 15 fallos por frecuencia:")
    for i, e in enumerate(fallos[:15], 1):
        print(f"  {i:>2}. {e.canonica:<24} {e.tribunal:<6} en {len(e.files):>2} sent.  {sorted(e.variantes)[0][:30]}")
    if acordadas:
        print("\nACORDADAS ruteadas fuera del corpus:")
        for e in acordadas:
            print(f"   - {e.canonica} ({len(e.files)} sent.)")
    if name_hits:
        print("\nLeading cases por nombre:")
        for label, fs in sorted(name_hits.items(), key=lambda x: -len(x[1])):
            print(f"   - {label}: {len(fs)} sent.")
    if scanned:
        print(f"\n⚠ PDFs sospechosos de escaneo (sin texto → el pase LLM/OCR debe cubrirlos): {len(scanned)}")
        for b, n in scanned:
            print(f"   - {b} ({n} chars)")
    print(f"\nEscrito: {csv_path}\n         {md_path}")

if __name__ == "__main__":
    main()
