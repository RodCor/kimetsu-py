from kimetsu.errors import (
    KimetsuAuthError,
    KimetsuError,
    KimetsuProtocolError,
    KimetsuRateLimitError,
    KimetsuToolError,
)


def test_hierarchy():
    for cls in (KimetsuAuthError, KimetsuRateLimitError, KimetsuToolError, KimetsuProtocolError):
        assert issubclass(cls, KimetsuError)

def test_rate_limit_carries_retry_after():
    e = KimetsuRateLimitError("slow down", retry_after=1.5)
    assert e.retry_after == 1.5

def test_tool_error_carries_code():
    e = KimetsuToolError("nope", code=-32601)
    assert e.code == -32601 and str(e) == "nope"
