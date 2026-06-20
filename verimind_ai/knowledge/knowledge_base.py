from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class KnowledgeItem:
    failure_type: str
    root_cause_hints: list[str]
    fix_hints: list[str]
    related_failure_types: list[str]


DEFAULT_KB: list[KnowledgeItem] = [
    KnowledgeItem(
        failure_type="CDC Violation",
        root_cause_hints=[
            "Signal crosses asynchronous clock domains without proper synchronization.",
            "Missing two-stage synchronizer or handshake synchronization for control/status signals.",
            "CDC path identified in logic without considering metastability protection.",
        ],
        fix_hints=[
            "Implement a two-stage (or multi-stage) synchronizer for single-bit control/status signals.",
            "Use a proven CDC handshake (request/ack) for multi-bit or level-sensitive transfers.",
            "Ensure constraints accurately describe clock domains and CDC false-paths are justified.",
        ],
        related_failure_types=["Lint / Rule Violation", "Unknown"],
    ),
    KnowledgeItem(
        failure_type="Timing Violation",
        root_cause_hints=[
            "Setup/hold slack is violated beyond timing constraints.",
            "Excessive combinational logic depth on the failing path.",
            "Incorrect or missing timing constraints (e.g., clock uncertainty, multicycle, false paths).",
        ],
        fix_hints=[
            "Inspect the top violating path (start/endpoints) and compare against similar historical failures.",
            "Apply pipelining or logic restructuring to reduce combinational depth.",
            "Review SDC constraints: clock periods, generated clocks, uncertainty, multicycle/false-paths.",
        ],
        related_failure_types=["Unknown"],
    ),
    KnowledgeItem(
        failure_type="Routing Congestion",
        root_cause_hints=[
            "Excessive cell density or insufficient routing resources in the impacted region.",
            "Poor placement/floorplan leading to long detours and congestion hotspots.",
        ],
        fix_hints=[
            "Adjust floorplan constraints (utilization, core area, region-based constraints).",
            "Re-run placement with different seeds/strategies; consider density/target utilization changes.",
            "Use routing congestion remedies: buffering, incremental optimization, or ECO-friendly reroutes.",
        ],
        related_failure_types=["Timing Violation"],
    ),
    KnowledgeItem(
        failure_type="Lint / Rule Violation",
        root_cause_hints=[
            "Violation of style or correctness rules (e.g., uninitialized signals, mismatched widths).",
            "Tool-reported lint errors causing functional or synthesis risk.",
        ],
        fix_hints=[
            "Inspect lint rule IDs and the exact source locations; apply the targeted fix rather than broad refactors.",
            "Resolve width/type mismatches and ensure deterministic initialization where required.",
        ],
        related_failure_types=["Simulation Failure", "Synthesis Error"],
    ),
    KnowledgeItem(
        failure_type="Synthesis Error",
        root_cause_hints=[
            "Synthesis encountered fatal error conditions (e.g., unsupported constructs, unresolved references).",
            "Incorrect SystemVerilog/HDL syntax or tool limitations.",
        ],
        fix_hints=[
            "Locate the failing source file/line; fix unsupported constructs or syntax issues.",
            "Validate compile order, include paths, and parameterization.",
        ],
        related_failure_types=["Simulation Failure", "Unknown"],
    ),
]


def get_knowledge_for_failure_type(failure_type: str) -> Optional[KnowledgeItem]:
    for item in DEFAULT_KB:
        if item.failure_type == failure_type:
            return item
    return None
