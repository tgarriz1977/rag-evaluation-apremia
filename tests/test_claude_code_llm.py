import json, types, pytest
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
