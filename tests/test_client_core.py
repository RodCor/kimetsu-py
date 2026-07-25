import pytest

from kimetsu import KimetsuClient


class FakeTransport:
    def __init__(self):
        self.calls = []

    def call(self, name, arguments):
        self.calls.append((name, arguments))
        return {"echo": name}


def test_core_methods_map_to_tools():
    t = FakeTransport()
    c = KimetsuClient(transport=t)
    c.context("how to migrate", tags=["db"])
    c.record("use just migrate", tags=["db"], kind="semantic_operator")
    c.status()
    c.insights()
    names = [n for n, _ in t.calls]
    assert names == ["kimetsu_brain_context", "kimetsu_brain_record",
                      "kimetsu_brain_status", "kimetsu_brain_insights"]
    assert t.calls[0][1] == {"query": "how to migrate", "tags": ["db"]}


def test_env_fallback(monkeypatch):
    monkeypatch.setenv("KIMETSU_REMOTE_URL", "https://b.test")
    monkeypatch.setenv("KIMETSU_REMOTE_TOKEN", "tok")
    monkeypatch.setenv("KIMETSU_REMOTE_REPO", "web")
    c = KimetsuClient()   # must not raise
    assert c is not None


def test_required_args_enforced_by_signature():
    t = FakeTransport()
    c = KimetsuClient(transport=t)
    with pytest.raises(TypeError):
        c.record("no tags")          # tags is required
    with pytest.raises(TypeError):
        c.memory.add("no scope")     # scope is required
    with pytest.raises(TypeError):
        c.benchmark.record_outcome() # task is required


def test_cite_is_reachable():
    """Citations are the signal the brain's ranking learns from — usefulness
    decay, the trust module's corroboration rule, and skill graduation all key
    off them. A client that cannot cite leaves the brain unable to tell what
    worked from what merely got retrieved, and the tool existed with no way to
    call it from here."""
    t = FakeTransport()
    c = KimetsuClient(transport=t)
    c.cite("01ABC")
    assert t.calls == [("kimetsu_brain_cite", {"memory_id": "01ABC"})]


def test_call_reaches_a_tool_the_sdk_does_not_model():
    """The brain grows tools faster than this package is republished."""
    t = FakeTransport()
    c = KimetsuClient(transport=t)
    c.call("kimetsu_brain_some_future_tool", a=1, b=None)
    assert t.calls == [("kimetsu_brain_some_future_tool", {"a": 1})]
