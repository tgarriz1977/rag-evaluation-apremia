from pathlib import Path
from corpus.cf_pba.parsear import parsear
from corpus.cf_pba.variantes import emitir_variantes

HTML = (Path(__file__).parent / "fixtures" / "cf_sample.html").read_text(encoding="utf-8")


def test_emite_tres_variantes(tmp_path):
    emitir_variantes(parsear(HTML), tmp_path)
    assert (tmp_path / "por-articulo" / "art-0001.md").exists()
    assert (tmp_path / "por-articulo" / "art-0184-bis.md").exists()
    caps = list((tmp_path / "por-capitulo").glob("*.md"))
    assert len(caps) == 2          # CAPÍTULO I y II del fixture
    assert (tmp_path / "doc-unico" / "codigo-fiscal.md").exists()


def test_header_ancla_consistente(tmp_path):
    emitir_variantes(parsear(HTML), tmp_path)
    art = (tmp_path / "por-articulo" / "art-0002.md").read_text(encoding="utf-8")
    assert art.startswith("### ARTÍCULO 2.")
    assert "(Texto según Ley 14880)" in art.splitlines()[0]
    unico = (tmp_path / "doc-unico" / "codigo-fiscal.md").read_text(encoding="utf-8")
    assert unico.count("### ARTÍCULO ") == 4   # mismo ancla en TODAS las variantes
