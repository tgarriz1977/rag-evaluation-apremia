from eval.runner import _checkpoint_path, _load_done, _mark_done


def test_checkpoint_roundtrip(tmp_path):
    cp = tmp_path / "cp.json"
    assert _load_done(cp) == set()
    _mark_done(cp, "LangChain", "simple", "ext-001")
    assert ("LangChain", "simple", "ext-001") in _load_done(cp)


def test_checkpoint_persists_multiple(tmp_path):
    cp = tmp_path / "cp.json"
    _mark_done(cp, "LangChain", "simple", "ext-001")
    _mark_done(cp, "LangChain", "agent", "ext-002")
    done = _load_done(cp)
    assert len(done) == 2 and ("LangChain", "agent", "ext-002") in done
