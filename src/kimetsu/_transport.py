from __future__ import annotations

import asyncio
import itertools
from typing import Any
from typing import Dict
from typing import Optional

import httpx

from .errors import KimetsuAuthError
from .errors import KimetsuProtocolError
from .errors import KimetsuRateLimitError
from .errors import KimetsuToolError

PROTOCOL_VERSION = "2024-11-05"


def build_call(name: str, arguments: Dict[str, Any], *, request_id: int) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "method": "tools/call",
            "params": {"name": name, "arguments": arguments}}


def _build_initialize(request_id: int, protocol_version: str) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "method": "initialize",
            "params": {"protocolVersion": protocol_version, "capabilities": {},
                       "clientInfo": {"name": "kimetsu-py", "version": "0.1.0"}}}


def parse_envelope(status_code: int, body: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
    if status_code in (401, 403):
        raise KimetsuAuthError(f"authentication failed (HTTP {status_code})")
    if status_code == 429:
        ra = headers.get("retry-after")
        retry_after: Optional[float] = None
        if ra:
            try:
                retry_after = float(ra)
            except ValueError:
                retry_after = None
        raise KimetsuRateLimitError("rate limited (HTTP 429)", retry_after=retry_after)
    if status_code >= 400:
        raise KimetsuProtocolError(f"unexpected HTTP {status_code}")
    if "error" in body:
        err = body["error"]
        raise KimetsuToolError(err.get("message", "tool error"), code=err.get("code"))
    if "result" not in body:
        raise KimetsuProtocolError("missing result in JSON-RPC envelope")
    result: Dict[str, Any] = body["result"]
    return result


class SyncTransport:
    def __init__(self, base_url: str, token: str, repo: str, *,
                 timeout: float = 30.0, protocol_version: str = PROTOCOL_VERSION,
                 client: Optional[httpx.Client] = None) -> None:
        self._url = f"{base_url.rstrip('/')}/mcp/{repo}"
        self._headers = {"authorization": f"Bearer {token}", "content-type": "application/json"}
        self._protocol_version = protocol_version
        self._ids = itertools.count(1)
        self._client = client or httpx.Client(timeout=timeout)
        self._initialized = False

    def _post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        resp = self._client.post(self._url, headers=self._headers, json=payload)
        try:
            body = resp.json() if resp.content else {}
        except ValueError:
            body = {}
        return parse_envelope(resp.status_code, body, dict(resp.headers))

    def _ensure_init(self) -> None:
        if self._initialized:
            return
        result = self._post(_build_initialize(next(self._ids), self._protocol_version))
        got = result.get("protocolVersion")
        if got and got != self._protocol_version:
            raise KimetsuProtocolError(f"server protocol {got} != {self._protocol_version}")
        self._initialized = True

    def call(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        self._ensure_init()
        return self._post(build_call(name, arguments, request_id=next(self._ids)))

    def close(self) -> None:
        self._client.close()


class AsyncTransport:
    def __init__(self, base_url: str, token: str, repo: str, *,
                 timeout: float = 30.0, protocol_version: str = PROTOCOL_VERSION,
                 client: Optional[httpx.AsyncClient] = None) -> None:
        self._url = f"{base_url.rstrip('/')}/mcp/{repo}"
        self._headers = {"authorization": f"Bearer {token}", "content-type": "application/json"}
        self._protocol_version = protocol_version
        self._ids = itertools.count(1)
        self._client = client or httpx.AsyncClient(timeout=timeout)
        self._initialized = False
        self._init_lock = asyncio.Lock()

    async def _post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        resp = await self._client.post(self._url, headers=self._headers, json=payload)
        try:
            body = resp.json() if resp.content else {}
        except ValueError:
            body = {}
        return parse_envelope(resp.status_code, body, dict(resp.headers))

    async def _ensure_init(self) -> None:
        if self._initialized:
            return
        async with self._init_lock:
            if self._initialized:
                return
            result = await self._post(_build_initialize(next(self._ids), self._protocol_version))
            got = result.get("protocolVersion")
            if got and got != self._protocol_version:
                raise KimetsuProtocolError(f"server protocol {got} != {self._protocol_version}")
            self._initialized = True

    async def call(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        await self._ensure_init()
        return await self._post(build_call(name, arguments, request_id=next(self._ids)))

    async def aclose(self) -> None:
        await self._client.aclose()
