"""Construye el LLM judge y los embeddings del evaluador desde config (config-driven)."""
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from .claude_code_llm import ClaudeCodeLLM


def build_evaluator_llm(cfg: dict):
    c = cfg.get("evaluator_llm", {})
    provider = c.get("provider", "openai")
    if provider == "claude-code":
        return LangchainLLMWrapper(ClaudeCodeLLM(model=c.get("model", "sonnet"),
                                                 timeout=int(c.get("timeout", 120))))
    if provider == "openai":
        return LangchainLLMWrapper(ChatOpenAI(model=c["model"], api_key=c.get("api_key", "dummy"),
                                              base_url=c.get("api_base"), temperature=0.0))
    raise ValueError(f"provider desconocido: {provider}")


def build_evaluator_embeddings(cfg: dict):
    e = cfg.get("evaluator_embeddings", {})
    return LangchainEmbeddingsWrapper(OpenAIEmbeddings(
        model=e["model"], api_key=e.get("api_key", "dummy"), base_url=e.get("api_base")))
