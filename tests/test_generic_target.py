import pytest, httpx
from eval.targets.generic_target import GenericTarget

@pytest.mark.asyncio
async def test_query_captura_contexts(monkeypatch):
    class _Resp:
        status_code = 200
        def json(self): return {"answer": "X", "contexts": ["chunk1", "chunk2"]}
    class _Client:
        def __init__(self, *a, **k): ...
        async def __aenter__(self): return self
        async def __aexit__(self, *a): ...
        async def post(self, *a, **k): return _Resp()
    monkeypatch.setattr(httpx, "AsyncClient", _Client)
    t = GenericTarget(name="LangChain", base_url="http://x", modes=["simple"])
    r = await t.query("q", "simple")
    assert r.retrieved_chunks == ["chunk1", "chunk2"]

@pytest.mark.asyncio
async def test_query_sin_contexts_da_lista_vacia(monkeypatch):
    class _Resp:
        status_code = 200
        def json(self): return {"answer": "X"}
    class _Client:
        def __init__(self, *a, **k): ...
        async def __aenter__(self): return self
        async def __aexit__(self, *a): ...
        async def post(self, *a, **k): return _Resp()
    monkeypatch.setattr(httpx, "AsyncClient", _Client)
    t = GenericTarget(name="LangChain", base_url="http://x", modes=["simple"])
    r = await t.query("q", "simple")
    assert r.retrieved_chunks == []

@pytest.mark.asyncio
async def test_retrieve_devuelve_chunks_con_meta(monkeypatch):
    class _Resp:
        status_code = 200
        def json(self): return {"chunks": [
            {"text": "### ARTÍCULO 157. ...", "articulo": "157", "source": "art-0157.md", "score": 0.91}]}
    class _Client:
        def __init__(self, *a, **k): ...
        async def __aenter__(self): return self
        async def __aexit__(self, *a): ...
        async def post(self, url, **k):
            assert url.endswith("/retrieve") and k["json"] == {"query": "q", "k": 5}
            return _Resp()
    monkeypatch.setattr(httpx, "AsyncClient", _Client)
    t = GenericTarget(name="LangChain", base_url="http://x", modes=["retrieve"])
    r = await t.retrieve("q", k=5)
    assert r.retrieved_meta[0]["articulo"] == "157"
    assert r.retrieved_chunks == ["### ARTÍCULO 157. ..."]
