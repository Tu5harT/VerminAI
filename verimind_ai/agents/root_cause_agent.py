from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from verimind_ai.knowledge.knowledge_base import get_knowledge_for_failure_type
from verimind_ai.pipeline.types import FailureHit


@dataclass(frozen=True)
class RootCauseResult:
    hit: FailureHit


def _first_or_none(items: list[str]) -> Optional[str]:
    return items[0] if items else None


def infer_root_cause(hit: FailureHit, context: str) -> RootCauseResult:
    """
    MVP root-cause inference:
    - use knowledge base hints for failure_type
    - lightly adapt based on context keywords
    """
    kb = get_knowledge_for_failure_type(hit.failure_type)
    root = None
    fix = None

    if kb:
        # pick first hint as default
        root = _first_or_none(kb.root_cause_hints)
        fix = _first_or_none(kb.fix_hints)

        # small contextual overrides
        lc = context.lower()
        if hit.failure_type == "CDC Violation" and "two-stage" in lc:
            root = "CDC violation likely due to missing proper two-stage synchronizer on the crossing path."
        if hit.failure_type == "Timing Violation" and "multicycle" in lc:
            root = "Timing violation may be caused by incorrect multicycle constraints (or missing multicycle exceptions)."
        if hit.failure_type == "Routing Congestion" and "util" in lc:
            root = "Routing congestion likely correlates with high utilization / placement density in the reported region."
        if hit.failure_type == "Lint / Rule Violation" and "width" in lc:
            root = "Lint violation likely stems from width/type mismatches or unintended truncation/extension."
        if hit.failure_type == "Synthesis Error" and "unsupported" in lc:
            root = "Synthesis error likely due to an unsupported HDL construct by the synthesis tool."

    new_hit = FailureHit(
        raw_message=hit.raw_message,
        failure_type=hit.failure_type,
        severity=hit.severity,
        affected_modules=hit.affected_modules,
        likely_root_cause=root or hit.likely_root_cause,
        suggested_fix=fix or hit.suggested_fix,
        confidence=hit.confidence,
    )
    return RootCauseResult(hit=new_hit)
