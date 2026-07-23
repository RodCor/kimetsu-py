from kimetsu import KimetsuClient


class FakeTransport:
    def __init__(self):
        self.calls = []

    def call(self, name, arguments):
        self.calls.append((name, arguments))
        return {}


def test_config_models_benchmark():
    t = FakeTransport()
    c = KimetsuClient(transport=t)
    c.config.show()
    c.models.list()
    c.benchmark.context("term-bench task")
    c.benchmark.record_outcome(task="t1", passed=True)
    assert [n for n, _ in t.calls] == [
        "kimetsu_brain_config_show", "kimetsu_brain_model_list",
        "kimetsu_benchmark_context", "kimetsu_benchmark_record_outcome",
    ]
    assert t.calls[2][1] == {"query": "term-bench task"}
    assert t.calls[3][1] == {"task": "t1", "passed": True}
