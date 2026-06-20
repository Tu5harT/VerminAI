from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass(frozen=True)
class FailureHit:
    raw_message: str
    failure_type: str
    severity: str
    affected_modules: list[str] = field(default_factory=list)
    likely_root_cause: Optional[str] = None
    suggested_fix: Optional[str] = None
    confidence: Optional[float] = None  # 0-100


@dataclass(frozen=True)
class FailureDocument:
    """
    A text document suitable for embedding/clustering, representing one detected failure occurrence.
    """
    signature: str
    failure_type_hint: str
    text: str
    hit: FailureHit
    source: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ClusterSummary:
    name: str
    label: str
    count: int
    signatures: list[str] = field(default_factory=list)
    representative_failure: Optional[FailureHit] = None
