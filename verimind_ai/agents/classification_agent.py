from __future__ import annotations

import re
from dataclasses import dataclass

from verimind_ai.pipeline.types import FailureHit


_SEVERITY_SCORE = {
    "Critical": 100,
    "High": 85,
    "Medium": 60,
    "Low": 35,
    "Unknown": 20,
}


@dataclass(frozen=True)
class ClassificationResult:
    hit: FailureHit
    confidence: float


def _confidence_for_failure_type(failure_type: str) -> float:
    t = failure_type.lower()
    if "cdc" in t:
        return 94
    if "timing" in t:
        return 90
    if "routing" in t:
        return 88
    if "lint" in t:
        return 82
    if "synthesis" in t:
        return 87
    if "simulation" in t:
        return 86
    if "unknown" in t:
        return 40
    return 55


def _confidence_adjust_from_text(text: str, base: float) -> float:
    t = text.lower()
    if any(k in t for k in ["fatal", "core dumped", "segmentation fault"]):
        return min(100.0, base + 7)
    if re.search(r"\b(assert|assertion|violation|violated)\b", t):
        return min(100.0, base + 5)
    if "warning" in t:
        return min(100.0, base - 10)
    return float(base)


def classify(hit: FailureHit, raw_evidence: str) -> ClassificationResult:
    base = _confidence_for_failure_type(hit.failure_type)
    conf = _confidence_adjust_from_text(raw_evidence, base)

    severity = hit.severity
    if severity not in _SEVERITY_SCORE:
        severity = "Unknown"

    # If confidence is very high, bump severity up where possible
    if conf >= 95 and severity in ["High", "Medium", "Unknown"]:
        severity = "Critical"
    elif conf >= 85 and severity == "Medium":
        severity = "High"

    new_hit = FailureHit(
        raw_message=hit.raw_message,
        failure_type=hit.failure_type,
        severity=severity,
        affected_modules=hit.affected_modules,
        likely_root_cause=hit.likely_root_cause,
        suggested_fix=hit.suggested_fix,
        confidence=round(conf, 1),
    )
    return ClassificationResult(hit=new_hit, confidence=float(round(conf, 1)))
