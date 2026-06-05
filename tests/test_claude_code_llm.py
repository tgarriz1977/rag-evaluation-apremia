import asyncio
import json
import types
import pytest
from eval.judges.claude_code_llm import ClaudeCodeLLM, ClaudeCodeError, ClaudeCodeRateLimit

def _fake_run(stdout: str, returncode: int = 0):
    def run(cmd, input=None, capture_output=True, text=True, timeout=None):
        return types.SimpleNamespace(returncode=returncode, stdout=stdout, stderr="")
    return run

def test_parse_ok(monkeypatch):
    out = json.dumps({"is_error": False, "api_error_status": None, "result": "FAITHFUL"})
    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", _fake_run(out))
    assert ClaudeCodeLLM(model="sonnet")._call("hola") == "FAITHFUL"

def test_not_logged_in_raises(monkeypatch):
    out = json.dumps({"is_error": False, "subtype": "success", "result": "Not logged in. Please run /login."})
    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", _fake_run(out))
    with pytest.raises(ClaudeCodeError):
        ClaudeCodeLLM()._call("hola")

def test_usage_limit_raises_ratelimit(monkeypatch):
    out = json.dumps({"is_error": False, "result": "Usage limit reached. Try later."})
    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", _fake_run(out))
    monkeypatch.setattr("eval.judges.claude_code_llm.time.sleep", lambda *_: None)
    with pytest.raises(ClaudeCodeRateLimit):
        ClaudeCodeLLM()._call("hola")

def test_empty_result_raises(monkeypatch):
    out = json.dumps({"is_error": False, "result": "   "})
    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", _fake_run(out))
    with pytest.raises(ClaudeCodeError):
        ClaudeCodeLLM()._call("hola")

def test_structured_output_fallback(monkeypatch):
    out = json.dumps({"is_error": False, "result": "", "structured_output": {"verdict": 1}})
    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", _fake_run(out))
    assert "verdict" in ClaudeCodeLLM()._call("hola")

def test_nonzero_returncode_raises(monkeypatch):
    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", _fake_run("", returncode=1))
    with pytest.raises(ClaudeCodeError):
        ClaudeCodeLLM()._call("hola")

def _fake_create_subprocess_exec(stdout: str, stderr: str = "", returncode: int = 0):
    class _FakeProc:
        def __init__(self):
            self.returncode = returncode
        async def communicate(self, _input=None):
            return stdout.encode(), stderr.encode()
        def kill(self):
            pass
        async def wait(self):
            return self.returncode
    async def create(*args, **kwargs):
        return _FakeProc()
    return create

@pytest.mark.asyncio
async def test_acall_ok(monkeypatch):
    out = json.dumps({"is_error": False, "api_error_status": None, "result": "FAITHFUL"})
    monkeypatch.setattr("eval.judges.claude_code_llm.asyncio.create_subprocess_exec",
                        _fake_create_subprocess_exec(out))
    assert await ClaudeCodeLLM(model="sonnet")._acall("hola") == "FAITHFUL"

@pytest.mark.asyncio
async def test_acall_nonzero_returncode_raises(monkeypatch):
    monkeypatch.setattr("eval.judges.claude_code_llm.asyncio.create_subprocess_exec",
                        _fake_create_subprocess_exec("", stderr="boom", returncode=1))
    with pytest.raises(ClaudeCodeError):
        await ClaudeCodeLLM()._acall("hola")


# ──────────────────────────────────────────────
# New retry tests
# ──────────────────────────────────────────────

def test_call_retries_then_succeeds(monkeypatch):
    """First call returns rate-limit; second call returns a valid result."""
    rate_out = json.dumps({"is_error": False, "result": "Usage limit reached. Try later."})
    ok_out = json.dumps({"is_error": False, "result": "FAITHFUL"})
    call_count = {"n": 0}

    def fake_run(cmd, input=None, capture_output=True, text=True, timeout=None):
        call_count["n"] += 1
        stdout = rate_out if call_count["n"] == 1 else ok_out
        return types.SimpleNamespace(returncode=0, stdout=stdout, stderr="")

    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", fake_run)
    monkeypatch.setattr("eval.judges.claude_code_llm.time.sleep", lambda *_: None)

    result = ClaudeCodeLLM(rate_limit_retries=3, rate_limit_base_delay=0.0)._call("hola")
    assert result == "FAITHFUL"
    assert call_count["n"] == 2


def test_call_persistent_ratelimit_raises(monkeypatch):
    """run always returns rate-limit; with retries=2 it should raise after 3 total calls."""
    rate_out = json.dumps({"is_error": False, "result": "Usage limit reached. Try later."})
    call_count = {"n": 0}

    def fake_run(cmd, input=None, capture_output=True, text=True, timeout=None):
        call_count["n"] += 1
        return types.SimpleNamespace(returncode=0, stdout=rate_out, stderr="")

    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", fake_run)
    monkeypatch.setattr("eval.judges.claude_code_llm.time.sleep", lambda *_: None)

    with pytest.raises(ClaudeCodeRateLimit):
        ClaudeCodeLLM(rate_limit_retries=2, rate_limit_base_delay=0.0)._call("hola")

    assert call_count["n"] == 3  # 1 initial + 2 retries


def test_call_other_error_not_retried(monkeypatch):
    """A non-rate-limit error (is_error=True) must propagate immediately without retry."""
    error_out = json.dumps({"is_error": True, "result": "some internal error"})
    call_count = {"n": 0}

    def fake_run(cmd, input=None, capture_output=True, text=True, timeout=None):
        call_count["n"] += 1
        return types.SimpleNamespace(returncode=0, stdout=error_out, stderr="")

    monkeypatch.setattr("eval.judges.claude_code_llm.subprocess.run", fake_run)
    monkeypatch.setattr("eval.judges.claude_code_llm.time.sleep", lambda *_: None)

    with pytest.raises(ClaudeCodeError):
        ClaudeCodeLLM(rate_limit_retries=3, rate_limit_base_delay=0.0)._call("hola")

    assert call_count["n"] == 1  # no retry


@pytest.mark.asyncio
async def test_acall_retries_then_succeeds(monkeypatch):
    """First async call returns rate-limit; second returns a valid result."""
    rate_out = json.dumps({"is_error": False, "result": "Usage limit reached. Try later."})
    ok_out = json.dumps({"is_error": False, "result": "FAITHFUL"})
    call_count = {"n": 0}

    def fake_create(*args, **kwargs):
        call_count["n"] += 1
        stdout = rate_out if call_count["n"] == 1 else ok_out

        class _FakeProc:
            returncode = 0

            async def communicate(self, _input=None):
                return stdout.encode(), b""

            def kill(self):
                pass

            async def wait(self):
                return 0

        async def _create():
            return _FakeProc()

        return _create()

    async def fake_sleep(*_):
        pass

    monkeypatch.setattr("eval.judges.claude_code_llm.asyncio.create_subprocess_exec", fake_create)
    monkeypatch.setattr("eval.judges.claude_code_llm.asyncio.sleep", fake_sleep)

    result = await ClaudeCodeLLM(rate_limit_retries=3, rate_limit_base_delay=0.0)._acall("hola")
    assert result == "FAITHFUL"
    assert call_count["n"] == 2
