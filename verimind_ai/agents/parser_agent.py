from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

from verimind_ai.pipeline.types import FailureHit


MODULE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\bmodule\s+([A-Za-z_][A-Za-z0-9_$]*)\b"),
    re.compile(r"\bDesign\s+([A-Za-z_][A-Za-z0-9_$]*)\b"),
    re.compile(r"\bAffected\s+module:\s*([A-Za-z_][A-Za-z0-9_$]*)\b", re.IGNORECASE),
    re.compile(r"\bin\s+([A-Za-z_][A-Za-z0-9_$]*)\b"),
]


@dataclass(frozen=True)
class ParseResult:
    hit: FailureHit
    context_snippet: str
    raw_evidence: str


def _read_text(logfile: Path, max_bytes: int = 20_000_000) -> str:
    data = logfile.read_bytes()
    if len(data) > max_bytes:
        data = data[:max_bytes]
    return data.decode("utf-8", errors="ignore")


def _extract_modules(text: str) -> list[str]:
    mods: list[str] = []
    for pat in MODULE_PATTERNS:
        for m in pat.finditer(text):
            mod = m.group(1)
            if mod and mod not in mods:
                mods.append(mod)
    return mods


def _severity_from_text(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["fatal", "segmentation fault", "core dumped", "critical", "error:"]):
        return "Critical"
    if any(k in t for k in ["warning", "warn "]):
        return "Medium"
    if any(k in t for k in ["failed", "failure", "assert", "assertion", "violation"]):
        return "High"
    return "Unknown"


FAIL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("CDC Violation", re.compile(r"\b(cdc|cdc violation|clock[- ]domain|asynchronous)\b", re.IGNORECASE)),
    ("Timing Violation", re.compile(r"\b(setup|hold)\s+violat|\bslack\b.*-|\bviolat(ed|ion)\b.*(setup|hold)", re.IGNORECASE)),
    ("Routing Congestion", re.compile(r"\b(rout(ing)?\s+congestion|congestion)\b", re.IGNORECASE)),
    ("Lint / Rule Violation", re.compile(r"\b(lint|linting)\b.*\b(error|warning|violation)\b", re.IGNORECASE)),
    ("Synthesis Error", re.compile(r"\b(synth|synthesis)\b.*\b(error|fatal|failed)\b", re.IGNORECASE)),
    ("Simulation Failure", re.compile(r"\b(assertion failed|fatal|runtime error|segmentation fault)\b", re.IGNORECASE)),
]


def _classify_failure_type_evidence(text: str) -> str:
    for label, pat in FAIL_PATTERNS:
        if pat.search(text):
            return label
    # Fallback
    if re.search(r"\b(error|fatal|failed|violation|assert)\b", text, flags=re.IGNORECASE):
        return "Unknown"
    return "None"


def parse_log_for_failures(logfile: Path) -> list[ParseResult]:
    """
    MVP parser:
    - scans for lines likely representing errors/failures
    - groups a short context window around each match
    - emits FailureHit candidates
    """
    text = _read_text(logfile)
    lines = text.splitlines()

    # precompute line indexes likely errors
    candidates: list[int] = []
    err_re = re.compile(r"\b(error|fatal|failed|failure|assert|violation|violated)\b", re.IGNORECASE)
    for i, line in enumerate(lines):
        if err_re.search(line):
            candidates.append(i)

    results: list[ParseResult] = []
    for idx in candidates:
        start = max(0, idx - 4)
        end = min(len(lines), idx + 6)
        snippet = "\n".join(lines[start:end]).strip()
        if not snippet:
            continue

        failure_type = _classify_failure_type_evidence(snippet)
        if failure_type == "None":
            continue

        severity = _severity_from_text(snippet)
        mods = _extract_modules(snippet)

        hit = FailureHit(
            raw_message=lines[idx].strip(),
            failure_type=failure_type,
            severity=severity,
            affected_modules=mods,
            likely_root_cause=None,
            suggested_fix=None,
            confidence=None,
        )

        results.append(ParseResult(hit=hit, context_snippet=snippet, raw_evidence=snippet))

    # Deduplicate by identical raw_message + failure_type
    dedup: dict[tuple[str, str], ParseResult] = {}
    for r in results:
        key = (r.hit.raw_message, r.hit.failure_type)
        if key not in dedup:
            dedup[key] = r
    return list(dedup.values())
