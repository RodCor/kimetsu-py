from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict


class _Base(BaseModel):
    model_config = ConfigDict(extra="allow")


class Memory(_Base):
    id: Optional[str] = None
    text: Optional[str] = None
    tags: Optional[List[str]] = None


class Context(_Base):
    """A retrieved context bundle.

    ``extra="allow"`` means every field the brain returns is reachable whether
    or not it is declared here. The fields below are declared because a caller
    should not have to know they exist to be told about them — in particular
    the three coverage fields, which are the difference between a bundle that
    answers the question and one that touches half of it. Those look identical
    from ``capsules`` alone, and treating them as the same thing is what the
    sycophancy literature measures.
    """

    capsules: List[Dict[str, Any]] = []
    #: True when nothing cleared the score floor. No tokens were spent.
    skipped: Optional[bool] = None
    #: Best composite score seen before the skip check.
    top_score: Optional[float] = None
    #: Share of the query's discriminating terms the capsules cover, in [0, 1].
    evidence_coverage: Optional[float] = None
    #: Discriminating query terms no returned capsule mentions.
    uncovered_terms: Optional[List[str]] = None
    #: A sentence written for the reader when coverage is partial.
    partial_evidence_notice: Optional[str] = None
    #: True when the question asked about order: capsules are oldest-first,
    #: each carrying the date it was recorded.
    chronological: Optional[bool] = None
    chronological_note: Optional[str] = None
    #: Present only on a session's first call, and only from a host with no
    #: session-start hook of its own (Cursor).
    warm_start: Optional[str] = None


class Status(_Base):
    initialized: Optional[bool] = None
    accepted: Optional[int] = None
