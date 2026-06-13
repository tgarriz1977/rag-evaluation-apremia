import httpx

from corpus.cf_pba import descargar as d

FICHA = '''<html><body>
<a href="/documentos/BM425Fax.pdf">Ver texto original</a>
<a href="/documentos/V9rqlUP0.html">Ver texto actualizado</a>
<footer>Última actualización: 02/06/2026</footer></body></html>'''


def test_resolver_link_y_fecha(monkeypatch):
    def fake_get(url, **kw):
        body = FICHA if "ar-b/ley" in url else "<html>ARTÍCULO 1</html>"
        return httpx.Response(200, text=body, request=httpx.Request("GET", url))

    monkeypatch.setattr(d.httpx, "get", fake_get)
    url, fecha = d.resolver_texto_actualizado("https://normas.gba.gob.ar/ar-b/ley/1986/10397/6417")
    assert url == "https://normas.gba.gob.ar/documentos/V9rqlUP0.html"
    assert fecha == "02/06/2026"


def test_descargar_guarda_raw_y_metadata(tmp_path, monkeypatch):
    def fake_get(url, **kw):
        body = FICHA if "ar-b/ley" in url else "<html><p><strong>ARTÍCULO 1°.</strong> texto</p></html>"
        return httpx.Response(200, text=body, request=httpx.Request("GET", url))

    monkeypatch.setattr(d.httpx, "get", fake_get)
    raw = d.descargar(raw_dir=tmp_path)
    assert raw.exists() and raw.suffix == ".html"
    assert (tmp_path / "metadata.yaml").exists()
