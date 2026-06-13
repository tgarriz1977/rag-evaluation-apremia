from pathlib import Path

from corpus.cf_pba.parsear import parsear

HTML = (Path(__file__).parent / "fixtures" / "cf_sample.html").read_text(encoding="utf-8")


def test_parsea_articulos_con_jerarquia():
    arts = parsear(HTML)
    assert [a.numero for a in arts] == ["1", "2", "184 bis", "349"]
    a1 = arts[0]
    assert a1.libro == "LIBRO PRIMERO - PARTE GENERAL"
    assert a1.titulo == "TÍTULO I" and a1.capitulo == "CAPÍTULO I"
    assert "obligaciones fiscales" in a1.texto


def test_texto_segun_y_bis():
    arts = {a.numero: a for a in parsear(HTML)}
    assert arts["2"].texto_segun == "Ley 14880"
    assert arts["184 bis"].capitulo == "CAPÍTULO II"
    assert arts["184 bis"].slug == "art-0184-bis"


def test_referencia_inline_no_corta_articulo():
    arts = {a.numero: a for a in parsear(HTML)}
    assert "Ver artículo 1" in arts["2"].texto   # la mención inline queda DENTRO del art. 2


def test_anexo_excluido():
    arts = parsear(HTML)
    assert all("tabla gigante" not in a.texto for a in arts)
