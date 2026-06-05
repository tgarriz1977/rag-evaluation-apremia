"""LLM de LangChain que delega en el CLI `claude -p` (plan Max). Contrato de robustez: cualquier
fallo o respuesta de auth/cupo => RAISE (RAGAS marca NaN), NUNCA 0.0 silencioso."""
import asyncio
import json
import re
import subprocess
import time
from typing import Any, List, Optional

from langchain_core.language_models.llms import LLM
from langchain_core.callbacks import CallbackManagerForLLMRun, AsyncCallbackManagerForLLMRun

_AUTH = re.compile(r"not logged in|invalid api key|please run|/login\b", re.I)
_RATE = re.compile(r"usage limit|rate limit|overloaded|too many requests", re.I)


class ClaudeCodeError(RuntimeError):
    pass


class ClaudeCodeRateLimit(ClaudeCodeError):
    pass


class ClaudeCodeLLM(LLM):
    model: str = "sonnet"
    timeout: int = 120
    system_prompt: str = (
        "Sos un motor de evaluación. Seguí EXACTAMENTE las instrucciones del mensaje y devolvé sólo lo pedido."
    )
    rate_limit_retries: int = 3
    rate_limit_base_delay: float = 10.0

    @property
    def _llm_type(self) -> str:
        return "claude-code-cli"

    def _cmd(self) -> List[str]:
        return [
            "claude", "-p", "--output-format", "json",
            "--model", self.model, "--allowedTools", "",
            "--system-prompt", self.system_prompt,
        ]

    def _parse(self, stdout: str) -> str:
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError as e:
            raise ClaudeCodeError(f"stdout no-JSON: {e}; head={stdout[:200]!r}")
        if not isinstance(data, dict):
            raise ClaudeCodeError(f"stdout JSON no es dict: type={type(data).__name__}, head={stdout[:200]!r}")
        if data.get("is_error") or data.get("api_error_status"):
            raise ClaudeCodeError(f"is_error/api_error: {str(data)[:200]}")
        text = (data.get("result") or "").strip()
        if not text and data.get("structured_output") is not None:
            text = json.dumps(data["structured_output"], ensure_ascii=False)
        if not text:
            raise ClaudeCodeError("result vacío")
        # Los mensajes de auth/cupo del CLI son blurbs cortos; arriba de 240 chars asumimos output legítimo y saltamos la heurística.
        if len(text) < 240:
            if _RATE.search(text):
                raise ClaudeCodeRateLimit(text[:200])
            if _AUTH.search(text):
                raise ClaudeCodeError(f"auth/login disfrazado de result: {text[:200]}")
        return text

    def _call(self, prompt: str, stop: Optional[List[str]] = None,
              run_manager: Optional[CallbackManagerForLLMRun] = None, **kwargs: Any) -> str:
        attempt = 0
        while True:
            try:
                try:
                    p = subprocess.run(self._cmd(), input=prompt, capture_output=True, text=True, timeout=self.timeout)
                except subprocess.TimeoutExpired as e:
                    raise ClaudeCodeError(f"timeout {self.timeout}s") from e
                if p.returncode != 0:
                    raise ClaudeCodeError(f"returncode {p.returncode}: {p.stderr[:200]}")
                return self._parse(p.stdout)
            except ClaudeCodeRateLimit:
                if attempt >= self.rate_limit_retries:
                    raise
                time.sleep(self.rate_limit_base_delay * (2 ** attempt))
                attempt += 1

    async def _acall(self, prompt: str, stop: Optional[List[str]] = None,
                     run_manager: Optional[AsyncCallbackManagerForLLMRun] = None, **kwargs: Any) -> str:
        attempt = 0
        while True:
            try:
                proc = await asyncio.create_subprocess_exec(
                    *self._cmd(), stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                )
                try:
                    out, err = await asyncio.wait_for(proc.communicate(prompt.encode()), timeout=self.timeout)
                except asyncio.TimeoutError as e:
                    proc.kill()
                    await proc.wait()
                    raise ClaudeCodeError(f"timeout {self.timeout}s") from e
                if proc.returncode != 0:
                    raise ClaudeCodeError(f"returncode {proc.returncode}: {err.decode()[:200]}")
                return self._parse(out.decode())
            except ClaudeCodeRateLimit:
                if attempt >= self.rate_limit_retries:
                    raise
                await asyncio.sleep(self.rate_limit_base_delay * (2 ** attempt))
                attempt += 1
