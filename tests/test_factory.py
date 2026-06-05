from eval.judges.factory import build_evaluator_llm
from eval.judges.claude_code_llm import ClaudeCodeLLM

def test_build_claude_code():
    cfg = {"evaluator_llm": {"provider": "claude-code", "model": "sonnet"}}
    llm = build_evaluator_llm(cfg)
    inner = getattr(llm, "langchain_llm", None)
    assert isinstance(inner, ClaudeCodeLLM)
    assert inner.model == "sonnet"

def test_build_openai_compat():
    cfg = {"evaluator_llm": {"provider": "openai", "model": "Arba/Qwen-Thinking",
                             "api_base": "https://apillm.test.arba.gov.ar", "api_key": "x"}}
    llm = build_evaluator_llm(cfg)
    assert llm is not None
