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


def test_anexo_de_cabecera_no_corta():
    """El CF real ES el 'ANEXO I' del Texto Ordenado: su 'ANEXO I' de CABECERA va ANTES
    del LIBRO PRIMERO y de los artículos. No debe cortar → deben parsearse TODOS."""
    html = """<html><body>
    <p style="text-align:center"><strong>ANEXO I</strong></p>
    <p style="text-align:center"><strong>LIBRO PRIMERO - PARTE GENERAL</strong></p>
    <p style="text-align:center"><strong>TÍTULO I</strong></p>
    <p><strong>ARTÍCULO 1°.</strong> Las obligaciones fiscales se regirán por este Código.</p>
    <p><strong>ARTÍCULO 2°.</strong> La aplicación corresponde a ARBA.</p>
    <p><strong>ARTÍCULO 349.</strong> Comuníquese al Poder Ejecutivo.</p>
    </body></html>"""
    arts = parsear(html)
    assert [a.numero for a in arts] == ["1", "2", "349"]  # NO 0
    assert arts[0].libro == "LIBRO PRIMERO - PARTE GENERAL"


def test_anexo_trailing_si_corta():
    """Contraparte: un ANEXO DESPUÉS de >=1 artículo sí trunca el corpus (anexo-tabla final)."""
    arts = parsear(HTML)  # el fixture tiene ANEXO al final, tras el art. 349
    assert "tabla gigante" not in arts[-1].texto
    assert [a.numero for a in arts] == ["1", "2", "184 bis", "349"]  # el último es 349, no hay nada tras el ANEXO


def test_sufijos_altos():
    """Sufijos ordinales altos del CF real (octies..duodecies) y quinqués con tilde:
    parsean con número correcto y slugs DISTINTOS entre sí y del número pelado."""
    html = """<html><body>
    <p style="text-align:center"><strong>LIBRO PRIMERO</strong></p>
    <p><strong>ARTÍCULO 184 quinqués.</strong> Régimen con tilde.</p>
    <p><strong>ARTÍCULO 227.</strong> Base.</p>
    <p><strong>ARTÍCULO 227 octies.</strong> Octavo.</p>
    <p><strong>ARTÍCULO 227 nonies.</strong> Noveno.</p>
    <p><strong>ARTÍCULO 227 decies.</strong> Décimo.</p>
    <p><strong>ARTÍCULO 227 undecies.</strong> Undécimo.</p>
    <p><strong>ARTÍCULO 227 duodecies.</strong> Duodécimo.</p>
    </body></html>"""
    arts = parsear(html)
    numeros = [a.numero for a in arts]
    assert numeros == ["184 quinqués", "227", "227 octies", "227 nonies",
                       "227 decies", "227 undecies", "227 duodecies"]
    slugs = [a.slug for a in arts]
    assert len(slugs) == len(set(slugs)), f"colisión de slugs: {slugs}"
    # "duodecies" no debe partirse como "decies"; quinqués → slug ASCII sin tilde
    porn = {a.numero: a.slug for a in arts}
    assert porn["184 quinqués"] == "art-0184-quinques"  # tilde normalizada
    assert porn["227 duodecies"] == "art-0227-duodecies"
    assert porn["227 decies"] == "art-0227-decies"
    assert porn["227"] == "art-0227"
