#!/usr/bin/env python3
"""Prep para el pase de completitud LLM: vuelca el texto extraido de cada sentencia substantiva a
/tmp/juris_txt/NN.txt y emite un manifest JSON (idx, file, path, len, det_cites) por stdout.
Substantiva = len>=6000 chars (las monitoria <6k son boilerplate ejecutivo sin discusion de jurisprudencia)."""
import zipfile, re, os, glob, subprocess, json
D = os.path.expanduser("~/ARBA/Rag/rag-evaluation/datasets/evaluacion-inicial/docs")
OUT = "/tmp/juris_txt"; os.makedirs(OUT, exist_ok=True)
THRESH = 6000

def docx_text(p):
    z=zipfile.ZipFile(p); out=[]
    for m in ("word/document.xml","word/footnotes.xml","word/endnotes.xml"):
        if m in z.namelist():
            x=z.read(m).decode("utf-8","ignore")
            x=re.sub(r"</w:p>","\n",x); x=re.sub(r"<w:tab/>|<w:br/>"," ",x)
            out += re.findall(r"<w:t\b[^>]*>(.*?)</w:t>", x, re.S)
    t="".join(out)
    for a,b in (("&amp;","&"),("&lt;","<"),("&gt;",">"),("&quot;",'"'),("&apos;","'")): t=t.replace(a,b)
    return t
def pdf_text(p):
    return subprocess.run(["pdftotext","-layout",p,"-"],capture_output=True,timeout=120).stdout.decode("utf-8","ignore")

RE_FALLOS = re.compile(r"Fallos[\s:,.]*((?:\d{2,3}\s*:\s*\d{1,4}\s*[,;y]?\s*)+)", re.I)
RE_TP = re.compile(r"(\d{2,3})\s*:\s*(\d{1,4})")
RE_SCBA = re.compile(r"\b(Ac|Rc|Rp|A|B|C|I|L|P)\.\s*(\d{1,3}(?:\.\d{3})+|\d{3,})\b")

files = sorted(glob.glob(D+"/*.docx")+glob.glob(D+"/*.pdf"))
manifest=[]; excluded=[]
for i,p in enumerate(files):
    t = docx_text(p) if p.endswith("docx") else pdf_text(p)
    t = re.sub(r"[ \t\xa0]+"," ",t)
    if len(t.strip()) < THRESH:
        excluded.append((os.path.basename(p), len(t.strip()))); continue
    det=set()
    for m in RE_FALLOS.finditer(t):
        for a,b in RE_TP.findall(m.group(1)): det.add(f"Fallos {int(a)}:{int(b)}")
    for m in RE_SCBA.finditer(t): det.add(f"{m.group(1)}. {m.group(2)}")
    idx=f"{len(manifest):02d}"; path=f"{OUT}/{idx}.txt"
    open(path,"w",encoding="utf-8").write(t)
    manifest.append({"idx":idx,"file":os.path.basename(p),"path":path,"len":len(t),"det_cites":sorted(det)})

print(json.dumps(manifest, ensure_ascii=False))
import sys
print(f"\n# {len(manifest)} archivos substantivos volcados a {OUT} (umbral {THRESH} chars).", file=sys.stderr)
print(f"# Excluidos {len(excluded)} (monitoria boilerplate < {THRESH} chars): " +
      ", ".join(f"{b[:30]}({n})" for b,n in excluded), file=sys.stderr)
