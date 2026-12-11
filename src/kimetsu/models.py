from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class _Base(BaseModel):
    model_config = ConfigDict(extra="allow")


class Memory(_Base):
    id: Optional[str] = None
    text: Optional[str] = None
    tags: Optional[list[str]] = None


class Context(_Base):
    capsules: list[dict[str, Any]] = []


class Status(_Base):
    initialized: Optional[bool] = None
    accepted: Optional[int] = None
