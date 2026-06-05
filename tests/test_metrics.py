import math, pytest
from eval import metrics

class _FakeMetric:
    def __init__(self, val=None, raises=None): self.val, self.raises = val, raises
    async def single_turn_ascore(self, sample):
        if self.raises: raise self.raises
        return self.val

@pytest.mark.asyncio
async def test_scores_dynamic(monkeypatch):
    monkeypatch.setattr(metrics, "_build_metrics", lambda cfg, names: {"answer_correctness": _FakeMetric(0.8)})
    out = await metrics.score_sample(pregunta="q", respuesta="a", reference="a", retrieved_contexts=[],
                                     names=["answer_correctness"], cfg={})
    assert out == {"answer_correctness": 0.8}

@pytest.mark.asyncio
async def test_failure_is_nan_not_zero(monkeypatch):
    monkeypatch.setattr(metrics, "_build_metrics", lambda cfg, names: {"faithfulness": _FakeMetric(raises=RuntimeError("boom"))})
    out = await metrics.score_sample(pregunta="q", respuesta="a", reference="a", retrieved_contexts=["c"],
                                     names=["faithfulness"], cfg={})
    assert math.isnan(out["faithfulness"])  # NUNCA 0.0

@pytest.mark.asyncio
async def test_skips_context_metric_without_contexts(monkeypatch):
    monkeypatch.setattr(metrics, "_build_metrics", lambda cfg, names: {"faithfulness": _FakeMetric(0.5)})
    out = await metrics.score_sample(pregunta="q", respuesta="a", reference="a", retrieved_contexts=[],
                                     names=["faithfulness"], cfg={})
    assert "faithfulness" not in out  # sin contexto => no se scorea (no 0.0)

@pytest.mark.asyncio
async def test_skips_reference_metric_without_reference(monkeypatch):
    monkeypatch.setattr(metrics, "_build_metrics", lambda cfg, names: {"answer_correctness": _FakeMetric(0.9)})
    out = await metrics.score_sample(pregunta="q", respuesta="a", reference=None, retrieved_contexts=[],
                                     names=["answer_correctness"], cfg={})
    assert "answer_correctness" not in out
