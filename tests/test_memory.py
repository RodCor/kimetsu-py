from kimetsu import KimetsuClient


class FakeTransport:
    def __init__(self):
        self.calls = []

    def call(self, name, arguments):
        self.calls.append((name, arguments))
        return {}


def test_memory_methods_map_to_tools():
    t = FakeTransport()
    c = KimetsuClient(transport=t)
    c.memory.search("q")
    c.memory.add("m", scope="project", kind="fact")
    c.memory.list()
    c.memory.top()
    c.memory.accept("prop1")
    c.memory.reject("prop2")
    c.memory.invalidate("mem3")
    c.memory.blame("run4")
    c.memory.proposals()
    c.memory.conflicts()
    c.memory.conflict_resolve()
    c.memory.prune()
    assert [n for n, _ in t.calls] == [
        "kimetsu_brain_memory_search", "kimetsu_brain_memory_add",
        "kimetsu_brain_memory_list", "kimetsu_brain_memory_top",
        "kimetsu_brain_memory_accept", "kimetsu_brain_memory_reject",
        "kimetsu_brain_memory_invalidate", "kimetsu_brain_memory_blame",
        "kimetsu_brain_memory_proposals", "kimetsu_brain_memory_conflicts",
        "kimetsu_brain_conflict_resolve", "kimetsu_brain_prune",
    ]
    assert t.calls[1][1] == {"text": "m", "scope": "project", "kind": "fact"}
    assert t.calls[4][1] == {"proposal_id": "prop1"}   # accept
    assert t.calls[5][1] == {"proposal_id": "prop2"}   # reject
    assert t.calls[6][1] == {"memory_id": "mem3"}      # invalidate
    assert t.calls[7][1] == {"run_id": "run4"}         # blame
