from __future__ import annotations
from typing import Any, Dict, List, Optional
import os
from ._transport import SyncTransport
from .models import Context, Memory, Status


def _clean(d: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in d.items() if v is not None}


class _Memory:
    def __init__(self, t: Any) -> None:
        self._t = t

    def search(self, query: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_search", _clean({"query": query, **kw}))
        return res

    def add(self, text: str, *, scope: str, kind: Optional[str] = None, **kw: Any) -> Memory:
        return Memory.model_validate(
            self._t.call("kimetsu_brain_memory_add", _clean({"text": text, "scope": scope, "kind": kind, **kw}))
        )

    def list(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_list", _clean(kw))
        return res

    def top(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_top", _clean(kw))
        return res

    def accept(self, proposal_id: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_accept", _clean({"proposal_id": proposal_id, **kw}))
        return res

    def reject(self, proposal_id: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_reject", _clean({"proposal_id": proposal_id, **kw}))
        return res

    def invalidate(self, memory_id: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_invalidate", _clean({"memory_id": memory_id, **kw}))
        return res

    def blame(self, run_id: str, **kw: Any) -> Dict[str, Any]:
        """Per-run citation attribution: which memories a run cited. Pass a run_id (ULID)."""
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_blame", _clean({"run_id": run_id, **kw}))
        return res

    def proposals(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_proposals", _clean(kw))
        return res

    def conflicts(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_memory_conflicts", _clean(kw))
        return res

    def conflict_resolve(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_conflict_resolve", _clean(kw))
        return res

    def prune(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_prune", _clean(kw))
        return res


class _Config:
    def __init__(self, t: Any) -> None:
        self._t = t

    def show(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_config_show", _clean(kw))
        return res


class _Models:
    def __init__(self, t: Any) -> None:
        self._t = t

    def list(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_model_list", _clean(kw))
        return res


class _Benchmark:
    def __init__(self, t: Any) -> None:
        self._t = t

    def context(self, query: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_benchmark_context", _clean({"query": query, **kw}))
        return res

    def record_outcome(self, task: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_benchmark_record_outcome", _clean({"task": task, **kw}))
        return res


class KimetsuClient:
    def __init__(self, base_url: Optional[str] = None, token: Optional[str] = None,
                 repo: Optional[str] = None, *, timeout: float = 30.0,
                 transport: Optional[Any] = None) -> None:
        if transport is not None:
            self._t = transport
        else:
            base_url = base_url or os.environ["KIMETSU_REMOTE_URL"]
            token = token or os.environ["KIMETSU_REMOTE_TOKEN"]
            repo = repo or os.environ["KIMETSU_REMOTE_REPO"]
            self._t = SyncTransport(base_url, token, repo, timeout=timeout)
        self.memory = _Memory(self._t)
        self.config = _Config(self._t)
        self.models = _Models(self._t)
        self.benchmark = _Benchmark(self._t)

    def context(self, query: str, *, tags: Optional[List[str]] = None, **kw: Any) -> Context:
        return Context.model_validate(
            self._t.call("kimetsu_brain_context", _clean({"query": query, "tags": tags, **kw}))
        )

    def record(self, lesson: str, *, tags: List[str],
               kind: Optional[str] = None, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call(
            "kimetsu_brain_record", _clean({"lesson": lesson, "tags": tags, "kind": kind, **kw})
        )
        return res

    def status(self) -> Status:
        return Status.model_validate(self._t.call("kimetsu_brain_status", {}))

    def insights(self) -> Dict[str, Any]:
        res: Dict[str, Any] = self._t.call("kimetsu_brain_insights", {})
        return res

    def cite(self, memory_id: str, **kw: Any) -> Dict[str, Any]:
        """Record that a memory materially helped.

        The signal the brain's ranking actually learns from: usefulness decay,
        the trust module's corroboration rule, and skill graduation all key off
        citations. A client that never cites leaves the brain unable to tell
        what worked from what merely got retrieved.
        """
        res: Dict[str, Any] = self._t.call("kimetsu_brain_cite", _clean({"memory_id": memory_id, **kw}))
        return res

    def call(self, name: str, **kw: Any) -> Dict[str, Any]:
        """Call any tool by name, including ones newer than this SDK.

        The brain grows tools faster than the SDK is republished, and a client
        with no way to reach a new one sends its users back to shelling out.
        """
        res: Dict[str, Any] = self._t.call(name, _clean(kw))
        return res

    def close(self) -> None:
        if hasattr(self._t, "close"):
            self._t.close()

    def __enter__(self) -> "KimetsuClient":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()
