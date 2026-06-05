"""RAGAS 0.2 data-driven. Cada métrica devuelve float o NaN ante fallo (NUNCA 0.0)."""
import math
import yaml
from pathlib import Path

from ragas import RunConfig
from ragas.dataset_schema import SingleTurnSample
from ragas.metrics import (
    AnswerCorrectness,
    FactualCorrectness,
    ResponseRelevancy,
    Faithfulness,
    LLMContextPrecisionWithoutReference,
    LLMContextRecall,
)
from .judges.factory import build_evaluator_llm, build_evaluator_embeddings

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yaml"
_llm = None
_emb = None

# métricas que requieren retrieved_contexts / reference
NEEDS_CONTEXT = {"faithfulness", "context_precision", "context_recall"}
NEEDS_REFERENCE = {"answer_correctness", "factual_correctness", "context_recall"}


def _models(cfg):
    global _llm, _emb
    if _llm is None:
        _llm = build_evaluator_llm(cfg)
        _emb = build_evaluator_embeddings(cfg)
    return _llm, _emb


def _build_metrics(cfg, names):
    llm, emb = _models(cfg)
    rc = RunConfig()
    fc = (cfg.get("eval", {}).get("factual_correctness") or {})

    def _ac():
        m = AnswerCorrectness(llm=llm, embeddings=emb); m.init(rc); return m

    def _rr():
        m = ResponseRelevancy(llm=llm, embeddings=emb); m.init(rc); return m

    def _fc():
        return FactualCorrectness(llm=llm, mode=fc.get("mode", "f1"), atomicity=fc.get("atomicity", "low"))

    registry = {
        "answer_correctness": _ac,
        "factual_correctness": _fc,
        "answer_relevancy": _rr,
        "faithfulness": lambda: Faithfulness(llm=llm),
        "context_precision": lambda: LLMContextPrecisionWithoutReference(llm=llm),
        "context_recall": lambda: LLMContextRecall(llm=llm),
    }
    return {n: registry[n]() for n in names if n in registry}


async def score_sample(pregunta, respuesta, reference, retrieved_contexts, names, cfg):
    """Devuelve {metric: float|nan}. Salta (no incluye) métricas sin sus inputs requeridos."""
    if cfg is None:
        cfg = yaml.safe_load(CONFIG_PATH.read_text())
    metrics_map = _build_metrics(cfg, names)
    out = {}
    for name, metric in metrics_map.items():
        if name in NEEDS_CONTEXT and not retrieved_contexts:
            continue  # inválida en este modo (p.ej. agent sin retrieval) — NO scorear 0
        if name in NEEDS_REFERENCE and not (reference and reference.strip()):
            continue
        sample = SingleTurnSample(
            user_input=pregunta,
            response=respuesta,
            reference=reference or None,
            retrieved_contexts=list(retrieved_contexts) if retrieved_contexts else None,
        )
        try:
            val = await metric.single_turn_ascore(sample)
            out[name] = float(val)
        except Exception as e:  # noqa: BLE001 — convertir a NaN explícito, jamás 0.0
            out[name] = math.nan
            out.setdefault("_errors", {})[name] = str(e)[:200]
    return out
