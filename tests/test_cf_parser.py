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


def test_cuerpo_titlecase_no_se_confunde_con_heading():
    """Headings estructurales son case-sensitive (MAYÚSCULAS). Una línea del cuerpo
    en titlecase que arranca con 'Título'/'Libro'/'Anexo' NO debe interpretarse como
    heading ni cortar el corpus (el caso 'Anexo' sería destructivo vía el break)."""
    html = """<html><body>
    <p style="text-align:center"><strong>LIBRO PRIMERO</strong></p>
    <p><strong>ARTÍCULO 10°.</strong> El gravamen recae sobre el inmueble.</p>
    <p>Título de propiedad del inmueble.</p>
    <p>Libro de actas del contribuyente.</p>
    <p>Anexo de respaldo documental.</p>
    <p style="text-align:center"><strong>ANEXO</strong></p>
    <p>tabla gigante que se excluye</p>
    </body></html>"""
    arts = {a.numero: a for a in parsear(html)}
    assert list(arts) == ["10"]  # el ANEXO real (mayúsculas) sí corta el corpus
    texto = arts["10"].texto
    assert "Título de propiedad del inmueble." in texto
    assert "Libro de actas del contribuyente." in texto
    assert "Anexo de respaldo documental." in texto
    assert "tabla gigante" not in texto  # el heading ANEXO en mayúsculas sí excluye
