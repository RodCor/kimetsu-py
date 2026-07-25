from __future__ import annotations
from typing import Any, Dict, List, Optional
import os
from ._transport import AsyncTransport
from .client import _clean
from .models import Context, Memory, Status


class _AsyncMemory:
    def __init__(self, t: Any) -> None:
        self._t = t

    async def search(self, query: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_search", _clean({"query": query, **kw}))
        return res

    async def add(self, text: str, *, scope: str, kind: Optional[str] = None, **kw: Any) -> Memory:
        return Memory.model_validate(await self._t.call("kimetsu_brain_memory_add", _clean({"text": text, "scope": scope, "kind": kind, **kw})))

    async def list(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_list", _clean(kw))
        return res

    async def top(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_top", _clean(kw))
        return res

    async def accept(self, proposal_id: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_accept", _clean({"proposal_id": proposal_id, **kw}))
        return res

    async def reject(self, proposal_id: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_reject", _clean({"proposal_id": proposal_id, **kw}))
        return res

    async def invalidate(self, memory_id: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_invalidate", _clean({"memory_id": memory_id, **kw}))
        return res

    async def blame(self, run_id: str, **kw: Any) -> Dict[str, Any]:
        """Per-run citation attribution: which memories a run cited. Pass a run_id (ULID)."""
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_blame", _clean({"run_id": run_id, **kw}))
        return res

    async def proposals(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_proposals", _clean(kw))
        return res

    async def conflicts(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_memory_conflicts", _clean(kw))
        return res

    async def conflict_resolve(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_conflict_resolve", _clean(kw))
        return res

    async def prune(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_prune", _clean(kw))
        return res


class _AsyncConfig:
    def __init__(self, t: Any) -> None:
        self._t = t

    async def show(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_config_show", _clean(kw))
        return res


class _AsyncModels:
    def __init__(self, t: Any) -> None:
        self._t = t

    async def list(self, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_model_list", _clean(kw))
        return res


class _AsyncBenchmark:
    def __init__(self, t: Any) -> None:
        self._t = t

    async def context(self, query: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_benchmark_context", _clean({"query": query, **kw}))
        return res

    async def record_outcome(self, task: str, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_benchmark_record_outcome", _clean({"task": task, **kw}))
        return res


class AsyncKimetsuClient:
    def __init__(self, base_url: Optional[str] = None, token: Optional[str] = None,
                 repo: Optional[str] = None, *, timeout: float = 30.0,
                 transport: Optional[Any] = None) -> None:
        if transport is not None:
            self._t = transport
        else:
            base_url = base_url or os.environ["KIMETSU_REMOTE_URL"]
            token = token or os.environ["KIMETSU_REMOTE_TOKEN"]
            repo = repo or os.environ["KIMETSU_REMOTE_REPO"]
            self._t = AsyncTransport(base_url, token, repo, timeout=timeout)
        self.memory = _AsyncMemory(self._t)
        self.config = _AsyncConfig(self._t)
        self.models = _AsyncModels(self._t)
        self.benchmark = _AsyncBenchmark(self._t)

    async def context(self, query: str, *, tags: Optional[List[str]] = None, **kw: Any) -> Context:
        return Context.model_validate(await self._t.call("kimetsu_brain_context", _clean({"query": query, "tags": tags, **kw})))

    async def record(self, lesson: str, *, tags: List[str],
                     kind: Optional[str] = None, **kw: Any) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_record", _clean({"lesson": lesson, "tags": tags, "kind": kind, **kw}))
        return res

    async def status(self) -> Status:
        return Status.model_validate(await self._t.call("kimetsu_brain_status", {}))

    async def insights(self) -> Dict[str, Any]:
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_insights", {})
        return res

    async def cite(self, memory_id: str, **kw: Any) -> Dict[str, Any]:
        """Record that a memory materially helped. See `KimetsuClient.cite`."""
        res: Dict[str, Any] = await self._t.call("kimetsu_brain_cite", _clean({"memory_id": memory_id, **kw}))
        return res

    async def call(self, name: str, **kw: Any) -> Dict[str, Any]:
        """Call any tool by name. See `KimetsuClient.call`."""
        res: Dict[str, Any] = await self._t.call(name, _clean(kw))
        return res

    async def aclose(self) -> None:
        if hasattr(self._t, "aclose"):
            await self._t.aclose()

    async def __aenter__(self) -> "AsyncKimetsuClient":
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.aclose()
