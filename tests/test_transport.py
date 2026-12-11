import httpx
import pytest
import respx

from kimetsu._transport import SyncTransport, build_call, parse_envelope
from kimetsu.errors import KimetsuAuthError, KimetsuRateLimitError, KimetsuToolError


def test_build_call_shape():
    body = build_call("kimetsu_brain_record", {"lesson": "x"}, request_id=7)
    assert body == {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
                    "params": {"name": "kimetsu_brain_record", "arguments": {"lesson": "x"}}}


def test_parse_result():
    env = {"jsonrpc": "2.0", "id": 1, "result": {"ok": True}}
    assert parse_envelope(200, env, {}) == {"ok": True}


def test_parse_tool_error():
    env = {"jsonrpc": "2.0", "id": 1, "error": {"code": -32000, "message": "not available in remote mode"}}
    with pytest.raises(KimetsuToolError) as ei:
        parse_envelope(200, env, {})
    assert ei.value.code == -32000


@pytest.mark.parametrize("code,exc", [(401, KimetsuAuthError), (403, KimetsuAuthError), (429, KimetsuRateLimitError)])
def test_parse_http_errors(code, exc):
    with pytest.raises(exc):
        parse_envelope(code, {}, {"retry-after": "2"} if code == 429 else {})


@respx.mock
def test_transport_call_hits_endpoint():
    route = respx.post("https://brain.test/mcp/web").mock(side_effect=[
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": {"capabilities": {}}}),  # initialize
        httpx.Response(200, json={"jsonrpc": "2.0", "id": 2, "result": {"ok": True}}),          # tools/call
    ])
    t = SyncTransport("https://brain.test", "tok_x", "web")
    assert t.call("kimetsu_brain_status", {}) == {"ok": True}
    assert route.calls.last.request.headers["authorization"] == "Bearer tok_x"


@respx.mock
def test_non_json_error_body_maps_to_typed_error():
    # A 401 with an HTML gateway body must raise KimetsuAuthError, not a JSON decode error.
    respx.post("https://brain.test/mcp/web").mock(
        return_value=httpx.Response(401, text="<html>401 Unauthorized</html>")
    )
    t = SyncTransport("https://brain.test", "tok_x", "web")
    with pytest.raises(KimetsuAuthError):
        t.call("kimetsu_brain_status", {})


def test_retry_after_http_date_degrades_to_none():
    from kimetsu.errors import KimetsuRateLimitError
    try:
        parse_envelope(429, {}, {"retry-after": "Wed, 21 Oct 2026 07:28:00 GMT"})
    except KimetsuRateLimitError as e:
        assert e.retry_after is None
    else:
        raise AssertionError("expected KimetsuRateLimitError")
