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


@respx.mock
@pytest.mark.asyncio
async def test_async_cite_and_call_stay_in_step_with_the_sync_client():
    """The two clients are one API in two flavours; a method on one and not the
    other is the drift this pairing exists to prevent."""
    route = respx.post("https://brain.test/mcp/web").mock(side_effect=[
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2024-11-05"}}),
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 2, "result": {"ok": True}}),
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 3, "result": {"ok": True}}),
    ])
    async with AsyncKimetsuClient("https://brain.test", "tok", "web") as c:
        await c.cite("01ABC")
        await c.call("kimetsu_brain_some_future_tool", a=1, b=None)
    params = [json.loads(call.request.content)["params"] for call in route.calls[1:]]
    assert params[0] == {"name": "kimetsu_brain_cite", "arguments": {"memory_id": "01ABC"}}
    assert params[1] == {
        "name": "kimetsu_brain_some_future_tool",
        "arguments": {"a": 1},
    }
