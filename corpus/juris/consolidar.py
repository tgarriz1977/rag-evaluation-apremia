#!/usr/bin/env python3
"""Consolida el inventario de citas de jurisprudencia: merge del pase DETERMINISTA (regex) + el pase de
COMPLETITUD LLM (por-nombre + propositions). Salida final: datasets/jurisprudencia/inventario-citas.{csv,md}.

Lee:
- corpus local (re-extrae determinista in-process, con atribucion por archivo)
- /tmp/juris_manifest.json (idx -> file del pase LLM)
- los .output JSON de los workflows de completitud (main + retry) pasados por argv
"""
import zipfile, re, os, glob, subprocess, json, sys
from collections import defaultdict

D = os.path.expanduser("~/ARBA/Rag/rag-evaluation/datasets/evaluacion-inicial/docs")
OUT_DIR = os.path.expanduser("~/ARBA/Rag/rag-evaluation/datasets/jurisprudencia")

def docx_text(p):
    z=zipfile.ZipFile(p); out=[]
    for m in ("word/document.xml","word/footnotes.xml","word/endnotes.xml"):
        if m in z.namelist():
            x=z.read(m).decode("utf-8","ignore"); x=re.sub(r"</w:p>","\n",x); x=re.sub(r"<w:tab/>|<w:br/>"," ",x)
            out += re.findall(r"<w:t\b[^>]*>(.*?)</w:t>", x, re.S)
    t="".join(out)
    for a,b in (("&amp;","&"),("&lt;","<"),("&gt;",">"),("&quot;",'"'),("&apos;","'")): t=t.replace(a,b)
    return t
def pdf_text(p):
    return subprocess.run(["pdftotext","-layout",p,"-"],capture_output=True,timeout=120).stdout.decode("utf-8","ignore")
def norm_ws(s): return re.sub(r"[ \t\xa0]+"," ",s)

RE_FALLOS = re.compile(r"Fallos[\s:,.]*((?:\d{2,3}\s*:\s*\d{1,4}\s*[,;y]?\s*)+)", re.I)
RE_TP = re.compile(r"(\d{2,3})\s*:\s*(\d{1,4})")
RE_SCBA = re.compile(r"\b(Ac|Rc|Rp|A|B|C|I|L|P)\.\s*(\d{1,3}(?:\.\d{3})+|\d{3,})\b")

def canon_num(d):
    if len(d)<=3: return d
    out=[]
    while len(d)>3: out.insert(0,d[-3:]); d=d[:-3]
    out.insert(0,d); return ".".join(out)

# clave normalizada + tipo a partir de un texto de cita (canonical/raw del LLM o variante del regex)
# SCBA se deduplica por DIGITOS (la misma causa se cita como "Ac. 79.847", "causa n 79847", "A. 79.847").
def classify(text):
    s = text
    m = RE_FALLOS.search(s) or re.search(r"\((\d{2,3})\s*:\s*(\d{1,4})\)", s)
    if m:
        if getattr(m, "re", None) is RE_FALLOS:
            t,p = RE_TP.findall(m.group(1))[0]
        else:
            t,p = m.group(1), m.group(2)
        return f"csjn:{int(t)}:{int(p)}", "CSJN-fallo", "CSJN", f"Fallos {int(t)}:{int(p)}"
    m = RE_SCBA.search(s)
    if m:
        pref=m.group(1); num=m.group(2); d=re.sub(r"\D","",num)
        if pref=="Ac" and "." not in num and len(d)==4:
            return f"acordada:{d}", "SCBA-acordada (NO juris)", "SCBA", f"Ac. {d}"
        if len(d)>=5:  # causas SCBA reales son de 5-6 digitos; <5 = docket CSJN (B.879, C.2.374) -> que lo tome el Fallos T:P
            return f"scba:{d}", "SCBA-fallo", "SCBA", f"{pref}. {canon_num(d)}"
    m = re.search(r"causa\s*n[°ºo]?\.?\s*([\d.]{5,})", s, re.I)
    if m:
        d=re.sub(r"\D","",m.group(1))
        if len(d)>=5: return f"scba:{d}", "SCBA-fallo", "SCBA", f"causa {canon_num(d)}"
    if "scba" in s.lower():  # fallback: contexto SCBA + numero de 5-6 digitos
        m=re.search(r"\b(\d{2}\.?\d{3}|\d{5,6})\b", s)
        if m:
            d=re.sub(r"\D","",m.group(1))
            if len(d)>=5: return f"scba:{d}", "SCBA-fallo", "SCBA", f"SCBA {canon_num(d)}"
    return None  # sin id formal

KNOWN = {  # nombre -> clave formal (linkea citas por-nombre a su id)
    "filcrosa":"csjn:326:3899","casa casmma":"csjn:332:616","casmma":"csjn:332:616",
    "volkswagen":"csjn:342:1903","rabinovich":"csjn:198:139","lubricom":"csjn:332:2108",
    "municipalidad de resistencia":"csjn:332:2108","bruno":"csjn:332:2250",
}

class E:
    def __init__(s,key,tipo,tribunal,canon):
        s.key=key; s.tipo=tipo; s.tribunal=tribunal; s.canon=canon
        s.variantes=set(); s.files=set(); s.ctx=""; s.props=[]; s.src=set(); s.names=set()

def main(out_paths):
    entries={}
    def get(key,tipo,trib,canon):
        if key not in entries: entries[key]=E(key,tipo,trib,canon)
        return entries[key]

    # ---- pase determinista (con atribucion por archivo) ----
    files=sorted(glob.glob(D+"/*.docx")+glob.glob(D+"/*.pdf"))
    for p in files:
        base=os.path.basename(p)
        t=norm_ws(docx_text(p) if p.endswith("docx") else pdf_text(p))
        for m in RE_FALLOS.finditer(t):
            for a,b in RE_TP.findall(m.group(1)):
                e=get(f"csjn:{int(a)}:{int(b)}","CSJN-fallo","CSJN",f"Fallos {int(a)}:{int(b)}")
                e.files.add(base); e.variantes.add(m.group(0).strip()[:50]); e.src.add("regex")
                if not e.ctx: e.ctx=norm_ws(t[max(0,m.start()-90):m.start()+110]).strip()
        for m in RE_SCBA.finditer(t):
            pref,num=m.group(1),m.group(2); d=re.sub(r"\D","",num)
            if pref=="Ac" and "." not in num and len(d)==4:
                e=get(f"acordada:{d}","SCBA-acordada (NO juris)","SCBA",f"Ac. {d}")
            elif len(d)>=5:
                e=get(f"scba:{d}","SCBA-fallo","SCBA",f"{pref}. {canon_num(d)}")
            else:
                continue  # B.879 / C.2.374 = docket CSJN (letra.numero.romano), no causa SCBA; lo captura el Fallos T:P
            e.files.add(base); e.variantes.add(m.group(0).strip()); e.src.add("regex")
            if not e.ctx: e.ctx=norm_ws(t[max(0,m.start()-90):m.start()+110]).strip()

    # ---- manifest idx -> file ----
    manifest=json.load(open("/tmp/juris_manifest.json"))
    idx2file={m["idx"]:m["file"] for m in manifest}

    # ---- pase de completitud (uno o mas .output) ----
    name_entries={}  # name-slug -> E (citas solo-por-nombre sin id conocido)
    llm_total=0
    for op in out_paths:
        try: data=json.load(open(op))
        except Exception as ex: print(f"  ! no pude leer {op}: {ex}",file=sys.stderr); continue
        res=data.get("result",data)
        for c in res.get("citations",[]):
            llm_total+=1
            fil=idx2file.get(c.get("idx"),"?")
            blob=f"{c.get('canonical','')} || {c.get('raw','')}"
            kind=c.get("kind","fallo")
            cl=classify(blob)
            if cl:
                key,tipo,trib,canon=cl
                if kind=="acordada" and not key.startswith("acordada:"):
                    pass  # el id manda; si el LLM dice acordada pero hay causa-id, confiar en el id
                e=get(key,tipo,trib,canon)
            else:
                # solo-por-nombre: intentar linkear a id conocido
                nm=re.sub(r"[^a-z0-9 ]","",(c.get("canonical","")).lower()).strip()
                linked=None
                for k,v in KNOWN.items():
                    if k in nm: linked=v; break
                if linked and linked in entries:
                    e=entries[linked]
                else:
                    slug=re.sub(r"[^a-z0-9]+","-",nm)[:46].strip("-") or "sin-nombre"
                    nk=f"name:{slug}"
                    if nk not in name_entries:
                        trib=c.get("court","otro")
                        name_entries[nk]=E(nk,"fallo-por-nombre (sin id formal en corpus)",trib,c.get("canonical","")[:70])
                    e=name_entries[nk]
            e.files.add(fil); e.src.add("llm")
            if c.get("canonical"): e.names.add(c["canonical"][:70])
            if c.get("proposition"): e.props.append(c["proposition"][:200])
            if not e.ctx and c.get("raw"): e.ctx=norm_ws(c["raw"])[:200]

    allents=list(entries.values())+list(name_entries.values())

    def is_fallo(e): return e.tipo.startswith(("CSJN","SCBA-fallo")) or e.tipo.startswith("fallo-por-nombre")
    fallos=[e for e in allents if is_fallo(e)]
    acordadas=[e for e in allents if "acordada" in e.tipo]
    fallos.sort(key=lambda e:(-len(e.files), e.canon))

    os.makedirs(OUT_DIR,exist_ok=True)
    with open(os.path.join(OUT_DIR,"inventario-citas.csv"),"w",newline="",encoding="utf-8") as f:
        import csv; w=csv.writer(f)
        w.writerow(["cita_canonica","tipo","tribunal","freq_archivos","fuente","variantes","proposicion_ejemplo","archivos"])
        for e in fallos+acordadas:
            w.writerow([e.canon,e.tipo,e.tribunal,len(e.files),"+".join(sorted(e.src)),
                        " | ".join(sorted(e.variantes))[:200],
                        (e.props[0] if e.props else e.ctx)[:220],
                        " ; ".join(sorted(b[:34] for b in e.files))])

    csjn=[e for e in fallos if e.tribunal=="CSJN" or e.key.startswith("csjn")]
    scba=[e for e in fallos if e.tribunal=="SCBA" or e.key.startswith("scba")]
    cam=[e for e in fallos if e.tribunal in ("Camara","otro") and e.key.startswith("name")]
    byname=[e for e in fallos if e.key.startswith("name")]
    with open(os.path.join(OUT_DIR,"inventario-citas.md"),"w",encoding="utf-8") as f:
        f.write("# Inventario de citas de jurisprudencia — sentencias de apremio (EXP-005)\n\n")
        f.write(f"Extraido de 51 sentencias (34 substantivas + 17 monitoria) en `{D}`.\n")
        f.write("Hibrido: regex determinista (precision) + pase de completitud LLM (recall por-nombre + propositions).\n\n")
        f.write(f"- **Fallos distintos: {len(fallos)}** (CSJN+SCBA con id + por-nombre)\n")
        f.write(f"  - con id formal (Fallos T:P / causa-ID): {len(fallos)-len(byname)}\n")
        f.write(f"  - solo por nombre (sin id en el corpus): {len(byname)}\n")
        f.write(f"- Acordadas reglamentarias (RUTEADAS FUERA del corpus): {len(acordadas)}\n\n")
        f.write("## Top fallos por frecuencia (nº de archivos que lo citan)\n\n")
        f.write("| # | Cita | Tribunal | Frec | Fuente | Proposición (holding) |\n|--|--|--|:--:|:--:|--|\n")
        for i,e in enumerate(fallos[:40],1):
            prop=(e.props[0] if e.props else e.ctx)[:90].replace("|","/")
            f.write(f"| {i} | **{e.canon}** | {e.tribunal} | {len(e.files)} | {'+'.join(sorted(e.src))} | {prop} |\n")
        if byname:
            f.write("\n## Fallos citados SOLO por nombre (necesitan resolucion nombre→id para sourcing)\n\n")
            for e in sorted(byname,key=lambda e:-len(e.files)):
                f.write(f"- **{e.canon}** ({e.tribunal}, {len(e.files)} arch.) — {(e.props[0] if e.props else '')[:120]}\n")
        if acordadas:
            f.write("\n## Acordadas (NO jurisprudencia — fuera del corpus)\n\n")
            for e in sorted(acordadas,key=lambda e:-len(e.files)):
                f.write(f"- **{e.canon}** ({len(e.files)} arch.)\n")

    print("="*70)
    print(f"FALLOS distintos: {len(fallos)}  (con id: {len(fallos)-len(byname)}, solo-nombre: {len(byname)})")
    print(f"  CSJN: {len(csjn)}  |  SCBA: {len(scba)}  |  por-nombre: {len(byname)}")
    print(f"ACORDADAS (fuera): {len(acordadas)}  |  citas LLM procesadas: {llm_total}")
    print("\nTOP 20:")
    for i,e in enumerate(fallos[:20],1):
        print(f"  {i:>2}. {e.canon:<22} {e.tribunal:<7} {len(e.files):>2} arch  [{'+'.join(sorted(e.src))}]")
    print(f"\nSOLO POR NOMBRE ({len(byname)}):")
    for e in sorted(byname,key=lambda e:-len(e.files)):
        print(f"   - {e.canon[:55]:<55} {e.tribunal:<7} {len(e.files)} arch")
    print(f"\nACORDADAS: {', '.join(sorted(e.canon for e in acordadas))}")
    print(f"\nEscrito: {OUT_DIR}/inventario-citas.csv / .md")

if __name__=="__main__":
    main(sys.argv[1:])
