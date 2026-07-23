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
