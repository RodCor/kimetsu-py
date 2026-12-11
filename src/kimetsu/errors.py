from __future__ import annotations

from typing import Optional


class KimetsuError(Exception):
    """Base class for all Kimetsu SDK errors."""


class KimetsuAuthError(KimetsuError):
    """HTTP 401 (missing/invalid token) or 403 (wrong repo / scope)."""


class KimetsuRateLimitError(KimetsuError):
    """HTTP 429."""

    def __init__(self, message: str, *, retry_after: Optional[float] = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class KimetsuToolError(KimetsuError):
    """A JSON-RPC `error` object returned in the MCP envelope."""

    def __init__(self, message: str, *, code: Optional[int] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class KimetsuProtocolError(KimetsuError):
    """Handshake failure or malformed JSON-RPC envelope."""
