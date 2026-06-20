from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from verimind_ai.pipeline.types import ClusterSummary


@dataclass(frozen=True)
class ReportResult:
    report_path: Path


def _md_escape(s: str) -> str:
    return s.replace("\n", " ").replace("|", "\\|")


def render_regression_report(
    *,
    regression_dir: Path,
    clusters: list[ClusterSummary],
    analyzed_failures: int,
    report_path: Path,
    memory_stats: Optional[list[dict[str, Any]]] = None,
) -> ReportResult:
    memory_stats = memory_stats or []

    lines: list[str] = []
    lines.append("# VERIMIND AI - Regression Report")
    lines.append("")
    lines.append("## Executive Summary")
    lines.append(f"- Regression directory: `{regression_dir}`")
    lines.append(f"- Analyzed failed tests / failure occurrences: **{analyzed_failures}**")
    lines.append(f"- Clusters found: **{len(clusters)}**")
    lines.append("")
    lines.append("## Cluster Analysis")
    lines.append("")

    for c in clusters:
        lines.append(f"### {c.name}")
        lines.append("")
        lines.append(f"- Failures: **{c.count}**")
        lines.append(f"- Failure type: `{_md_escape(c.label)}`")
        if c.representative_failure:
            rf = c.representative_failure
            lines.append(f"- Representative severity: `{_md_escape(rf.severity)}`")
            if rf.likely_root_cause:
                lines.append(f"- Likely root cause: {_md_escape(rf.likely_root_cause)}")
            if rf.suggested_fix:
                lines.append(f"- Suggested fix: {_md_escape(rf.suggested_fix)}")
        if c.signatures:
            lines.append("")
            lines.append("**Signatures (sample):**")
            for sig in c.signatures[:5]:
                lines.append(f"- `{_md_escape(sig)}`")
            if len(c.signatures) > 5:
                lines.append(f"- ...and {len(c.signatures)-5} more")
        lines.append("")

    if memory_stats:
        lines.append("## Historical Comparisons (Memory)")
        lines.append("")
        # Show top N memory matches
        for ms in memory_stats[:10]:
            sig = ms.get("signature", "")
            ftype = ms.get("failure_type", "")
            occ = ms.get("occurrences", 0)
            rate = ms.get("success_rate")
            fix = ms.get("most_successful_fix")
            lines.append(f"- `{_md_escape(sig)}` ({_md_escape(ftype)}): occurrences={occ}, success_rate={rate if rate is not None else 'n/a'}")
            if fix:
                lines.append(f"  - Most successful fix: {_md_escape(fix)}")
        lines.append("")

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ReportResult(report_path=report_path)
