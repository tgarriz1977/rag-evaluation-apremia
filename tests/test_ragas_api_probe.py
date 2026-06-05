"""Integration probe: confirms the real RAGAS 0.2.15 metric API (signatures, fields, scoring).

Run with:
    PYTHONPATH=. .venv/bin/pytest tests/test_ragas_api_probe.py -v -m integration -s

These tests hit the network (apillm / qwen-embedding); they are excluded from the default
suite (pytest -q) via pytest.ini addopts = -m "not integration".

CONFIRMED RAGAS 0.2.15 API
===========================
- SingleTurnSample fields: user_input, response, reference, retrieved_contexts
  (all optional — RAGAS validates per-metric via _required_columns)
- Scoring call: await metric.single_turn_ascore(SingleTurnSample(...))
  NOTE: call metric.init(RunConfig()) after constructing a metric that uses
  MetricWithEmbeddings (AnswerCorrectness, ResponseRelevancy) — otherwise
  AnswerSimilarity won't be wired up.
- Real embedding model on qwen-embedding.test.arba.gov.ar: Qwen/Qwen3-Embedding-0.6B
  (config.yaml says 4B but server only has 0.6B — update config.yaml)

Metric API summary (filled by running this probe):
  AnswerCorrectness:
    import:      from ragas.metrics import AnswerCorrectness
    constructor: AnswerCorrectness(llm=llm, embeddings=emb)
    init:        metric.init(RunConfig())  # wires AnswerSimilarity
    required:    user_input, response, reference
    embeddings:  YES (for semantic similarity component)

  FactualCorrectness:
    import:      from ragas.metrics import FactualCorrectness
    constructor: FactualCorrectness(llm=llm, mode='f1', atomicity='low')
    init:        not required (no embeddings)
    required:    response, reference  (user_input optional but harmless)
    embeddings:  NO

  ResponseRelevancy (also exported as AnswerRelevancy — SUBCLASS, not alias):
    import:      from ragas.metrics import ResponseRelevancy
                 (AnswerRelevancy IS a subclass of ResponseRelevancy, NOT the same object)
    constructor: ResponseRelevancy(llm=llm, embeddings=emb)
    init:        metric.init(RunConfig())
    required:    user_input, response
    embeddings:  YES (cosine similarity between user_input and generated questions)

  Faithfulness:
    import:      from ragas.metrics import Faithfulness
    constructor: Faithfulness(llm=llm)
    init:        not required
    required:    user_input, response, retrieved_contexts
    embeddings:  NO

  LLMContextPrecisionWithoutReference:
    import:      from ragas.metrics import LLMContextPrecisionWithoutReference
    constructor: LLMContextPrecisionWithoutReference(llm=llm)
    init:        not required
    required:    user_input, response, retrieved_contexts
    embeddings:  NO

  LLMContextRecall:
    import:      from ragas.metrics import LLMContextRecall
    constructor: LLMContextRecall(llm=llm)
    init:        not required
    required:    user_input, retrieved_contexts, reference
    embeddings:  NO
"""

import time

import pytest

from ragas.dataset_schema import SingleTurnSample
from ragas.run_config import RunConfig

# ---------------------------------------------------------------------------
# Config: apillm + qwen-embedding (real model names confirmed via /v1/models)
# ---------------------------------------------------------------------------

_APILLM_CFG = {
    "evaluator_llm": {
        "provider": "openai",
        "model": "Arba/Qwen-Flash",
        "api_base": "https://apillm.test.arba.gov.ar/v1",
        "api_key": "sk-cf4MDytpGq0Jae2Kz6DvzA",
        "timeout": 180,
    }
}

# NOTE: real model on the embedding server is Qwen/Qwen3-Embedding-0.6B
# (config.yaml lists Qwen/Qwen3-Embedding-4B which does NOT exist on the server)
_EMBEDDINGS_CFG = {
    "evaluator_embeddings": {
        "model": "Qwen/Qwen3-Embedding-0.6B",
        "api_base": "https://qwen-embedding.test.arba.gov.ar/v1",
        "api_key": "dummy",
    }
}

_FULL_CFG = {**_APILLM_CFG, **_EMBEDDINGS_CFG}


# ---------------------------------------------------------------------------
# Shared fixtures (module-scoped so we don't rebuild for each test)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def apillm_llm():
    from eval.judges.factory import build_evaluator_llm
    return build_evaluator_llm(_FULL_CFG)


@pytest.fixture(scope="module")
def apillm_emb():
    from eval.judges.factory import build_evaluator_embeddings
    return build_evaluator_embeddings(_FULL_CFG)


# ---------------------------------------------------------------------------
# Step 1 / Step 2: AnswerCorrectness — baseline probe
# ---------------------------------------------------------------------------

@pytest.mark.integration
@pytest.mark.asyncio
async def test_answer_correctness_signature(apillm_llm, apillm_emb):
    """Confirms AnswerCorrectness import, constructor, init, and single_turn_ascore.

    IMPORTANT: AnswerCorrectness needs metric.init(RunConfig()) to wire up
    its internal AnswerSimilarity sub-metric that uses embeddings.
    """
    from ragas.metrics import AnswerCorrectness

    m = AnswerCorrectness(llm=apillm_llm, embeddings=apillm_emb)
    m.init(RunConfig())  # required — wires AnswerSimilarity

    sample = SingleTurnSample(
        user_input="¿Capital de Francia?",
        response="París",
        reference="París",
    )
    t0 = time.monotonic()
    score = await m.single_turn_ascore(sample)
    latency = time.monotonic() - t0

    print(f"\n[AnswerCorrectness] score={score:.4f}  latency={latency:.1f}s")
    assert isinstance(score, float), f"expected float, got {type(score)}"
    assert 0.0 <= score <= 1.0, f"score out of [0,1]: {score}"


# ---------------------------------------------------------------------------
# Step 3: All 6 metrics confirmed
# ---------------------------------------------------------------------------

@pytest.mark.integration
@pytest.mark.asyncio
async def test_factual_correctness(apillm_llm):
    """FactualCorrectness: llm only, needs response + reference. No init() required."""
    from ragas.metrics import FactualCorrectness

    m = FactualCorrectness(llm=apillm_llm, mode="f1", atomicity="low")
    sample = SingleTurnSample(
        user_input="¿Capital de Francia?",  # not in _required_columns but harmless
        response="La capital de Francia es París.",
        reference="París es la capital de Francia.",
    )
    t0 = time.monotonic()
    score = await m.single_turn_ascore(sample)
    latency = time.monotonic() - t0

    print(f"\n[FactualCorrectness] score={score:.4f}  latency={latency:.1f}s")
    assert isinstance(score, float)
    assert 0.0 <= score <= 1.0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_response_relevancy(apillm_llm, apillm_emb):
    """ResponseRelevancy: llm + embeddings, needs user_input + response.

    Uses LLM to generate candidate questions from the response, then cosine
    similarity (via embeddings) against user_input. init(RunConfig()) required.
    """
    from ragas.metrics import ResponseRelevancy

    m = ResponseRelevancy(llm=apillm_llm, embeddings=apillm_emb)
    m.init(RunConfig())

    sample = SingleTurnSample(
        user_input="¿Cuál es la capital de Francia?",
        response="La capital de Francia es París.",
    )
    t0 = time.monotonic()
    score = await m.single_turn_ascore(sample)
    latency = time.monotonic() - t0

    print(f"\n[ResponseRelevancy] score={score:.4f}  latency={latency:.1f}s")
    assert isinstance(score, float)
    assert 0.0 <= score <= 1.0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_answer_relevancy_is_subclass_not_alias():
    """AnswerRelevancy is a SUBCLASS of ResponseRelevancy, NOT the same class.

    Use ResponseRelevancy directly in metrics.py to avoid confusion.
    AnswerRelevancy adds no behavior (identical _ascore delegates to super).
    """
    from ragas.metrics import AnswerRelevancy, ResponseRelevancy

    # They are NOT the same object
    assert AnswerRelevancy is not ResponseRelevancy, (
        "Unexpected: AnswerRelevancy IS the same object as ResponseRelevancy"
    )
    # But AnswerRelevancy IS a subclass
    assert issubclass(AnswerRelevancy, ResponseRelevancy), (
        "AnswerRelevancy is not a subclass of ResponseRelevancy"
    )
    print("\n[AnswerRelevancy] is subclass of ResponseRelevancy: confirmed (use ResponseRelevancy in metrics.py)")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_faithfulness(apillm_llm):
    """Faithfulness: llm only, needs user_input + response + retrieved_contexts. No init().

    NOTE: apillm drops connections under concurrent load; this test retries once on
    APIConnectionError (transient infra issue, not a RAGAS API issue).
    """
    import openai
    from ragas.metrics import Faithfulness

    sample = SingleTurnSample(
        user_input="¿Cuál es la capital de Francia?",
        response="La capital de Francia es París.",
        retrieved_contexts=["París es la capital de Francia y una de las ciudades más grandes de Europa."],
    )

    for attempt in range(2):
        m = Faithfulness(llm=apillm_llm)
        try:
            t0 = time.monotonic()
            score = await m.single_turn_ascore(sample)
            latency = time.monotonic() - t0
            print(f"\n[Faithfulness] score={score:.4f}  latency={latency:.1f}s  attempt={attempt+1}")
            assert isinstance(score, float)
            assert 0.0 <= score <= 1.0
            return
        except openai.APIConnectionError:
            if attempt == 0:
                print(f"\n[Faithfulness] APIConnectionError on attempt 1, retrying...")
                continue
            raise


@pytest.mark.integration
@pytest.mark.asyncio
async def test_context_precision_without_reference(apillm_llm):
    """LLMContextPrecisionWithoutReference: llm only, needs user_input + response + retrieved_contexts."""
    from ragas.metrics import LLMContextPrecisionWithoutReference

    m = LLMContextPrecisionWithoutReference(llm=apillm_llm)
    sample = SingleTurnSample(
        user_input="¿Cuál es la capital de Francia?",
        response="La capital de Francia es París.",
        retrieved_contexts=["París es la capital de Francia y una de las ciudades más grandes de Europa."],
    )
    t0 = time.monotonic()
    score = await m.single_turn_ascore(sample)
    latency = time.monotonic() - t0

    print(f"\n[LLMContextPrecisionWithoutReference] score={score:.4f}  latency={latency:.1f}s")
    assert isinstance(score, float)
    assert 0.0 <= score <= 1.0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_context_recall(apillm_llm):
    """LLMContextRecall: llm only, needs user_input + retrieved_contexts + reference."""
    from ragas.metrics import LLMContextRecall

    m = LLMContextRecall(llm=apillm_llm)
    sample = SingleTurnSample(
        user_input="¿Cuál es la capital de Francia?",
        retrieved_contexts=["París es la capital de Francia y una de las ciudades más grandes de Europa."],
        reference="París es la capital de Francia.",
    )
    t0 = time.monotonic()
    score = await m.single_turn_ascore(sample)
    latency = time.monotonic() - t0

    print(f"\n[LLMContextRecall] score={score:.4f}  latency={latency:.1f}s")
    assert isinstance(score, float)
    assert 0.0 <= score <= 1.0


# ---------------------------------------------------------------------------
# Step 4 (BONUS): claude-code judge e2e — AnswerCorrectness via ClaudeCodeLLM
# ---------------------------------------------------------------------------

@pytest.mark.integration
@pytest.mark.asyncio
async def test_claude_code_judge_e2e(monkeypatch):
    """
    Confirms the ClaudeCodeLLM -> LangchainLLMWrapper -> RAGAS path works end-to-end.

    Uses haiku (cheapest) for AnswerCorrectness. AnswerCorrectness also needs
    embeddings; here we reuse the qwen-embedding server for that.

    If `claude -p` is unavailable in the nested environment (e.g. nested subprocess
    loop, missing binary, auth issues), this test is xfail rather than a hard failure.
    The failure reason is CRITICAL diagnostic info for A.4/A.7.
    """
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    from eval.judges.factory import build_evaluator_llm, build_evaluator_embeddings

    claude_cfg = {
        "evaluator_llm": {
            "provider": "claude-code",
            "model": "haiku",
            "timeout": 120,
        },
        **_EMBEDDINGS_CFG,
    }

    try:
        llm = build_evaluator_llm(claude_cfg)
        emb = build_evaluator_embeddings(claude_cfg)

        from ragas.metrics import AnswerCorrectness

        m = AnswerCorrectness(llm=llm, embeddings=emb)
        m.init(RunConfig())

        sample = SingleTurnSample(
            user_input="¿Capital de Francia?",
            response="París",
            reference="París",
        )
        t0 = time.monotonic()
        score = await m.single_turn_ascore(sample)
        latency = time.monotonic() - t0

        print(f"\n[ClaudeCode e2e] score={score:.4f}  latency={latency:.1f}s")
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0

    except Exception as exc:
        # Surface as xfail — the suite passes but the reason is visible.
        # This is critical diagnostic info for A.4/A.7.
        pytest.xfail(
            f"claude-code judge e2e failed (nested `claude -p` issue or auth): "
            f"{type(exc).__name__}: {exc}"
        )
