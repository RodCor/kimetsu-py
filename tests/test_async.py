import json

import httpx
import pytest
import respx

from kimetsu import AsyncKimetsuClient


@respx.mock
@pytest.mark.asyncio
async def test_async_context_matches_sync_wire():
    route = respx.post("https://brain.test/mcp/web").mock(side_effect=[
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2024-11-05"}}),
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 2, "result": {"capsules": []}}),
    ])
    async with AsyncKimetsuClient("https://brain.test", "tok", "web") as c:
        ctx = await c.context("q", tags=["a"])
    assert ctx.capsules == []
    sent = route.calls.last.request
    assert sent.headers["authorization"] == "Bearer tok"
    assert json.loads(sent.content)["params"] == {
        "name": "kimetsu_brain_context",
        "arguments": {"query": "q", "tags": ["a"]},
    }


@respx.mock
@pytest.mark.asyncio
async def test_async_memory_add_maps_and_wraps():
    respx.post("https://brain.test/mcp/web").mock(side_effect=[
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2024-11-05"}}),
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 2, "result": {"id": "01ABC", "text": "m"}}),
    ])
    async with AsyncKimetsuClient("https://brain.test", "tok", "web") as c:
        m = await c.memory.add("m", scope="project")
    assert m.id == "01ABC"
