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
