"""CLI: python -m corpus.cf_pba [--solo-parsear]  — descarga (si falta), parsea y emite variantes."""
import argparse
from pathlib import Path

from .descargar import RAW_DIR, descargar
from .parsear import parsear
from .variantes import emitir_variantes

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-parsear", action="store_true", help="usa el raw ya descargado")
    args = ap.parse_args()
    raw = RAW_DIR / "cf_texto_actualizado.html"
    if not args.solo_parsear or not raw.exists():
        raw = descargar()
    arts = parsear(raw.read_text(encoding="utf-8"))
    print(f"artículos parseados: {len(arts)}")
    assert len(arts) >= 349, f"esperaba >=349 artículos, hay {len(arts)} — revisar parser/fuente"
    emitir_variantes(arts, RAW_DIR.parent / "corpus")
    print("variantes emitidas en datasets/codigo-fiscal/corpus/")
