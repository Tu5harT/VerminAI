from __future__ import annotations

from dataclasses import dataclass

from verimind_ai.pipeline.types import FailureHit
from verimind_ai.knowledge.knowledge_base import get_knowledge_for_failure_type


@dataclass(frozen=True)
class FixRecommendationResult:
    hit: FailureHit


def recommend_fix(hit: FailureHit, context: str) -> FixRecommendationResult:
    kb = get_knowledge_for_failure_type(hit.failure_type)

    fix = hit.suggested_fix
    if kb and fix is None:
        fix = kb.fix_hints[0] if kb.fix_hints else None

    # lightweight contextual tweaks
    lc = context.lower()
    if hit.failure_type == "CDC Violation" and "handshake" in lc and kb:
        fix = kb.fix_hints[1] if len(kb.fix_hints) > 1 else fix
    if hit.failure_type == "Timing Violation" and "constraint" in lc and kb:
        fix = kb.fix_hints[2] if len(kb.fix_hints) > 2 else fix

    new_hit = FailureHit(
        raw_message=hit.raw_message,
        failure_type=hit.failure_type,
        severity=hit.severity,
        affected_modules=hit.affected_modules,
        likely_root_cause=hit.likely_root_cause,
        suggested_fix=fix,
        confidence=hit.confidence,
    )
    return FixRecommendationResult(hit=new_hit)
