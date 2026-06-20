from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Optional

import numpy as np

from verimind_ai.agents.classification_agent import classify
from verimind_ai.agents.clustering_agent import cluster_failure_documents
from verimind_ai.agents.fix_recommender_agent import recommend_fix
from verimind_ai.agents.parser_agent import parse_log_for_failures
from verimind_ai.agents.report_agent import render_regression_report
from verimind_ai.agents.root_cause_agent import infer_root_cause
from verimind_ai.memory.sqlite_store import SQLiteFailureMemoryStore
from verimind_ai.models.embedder import Embedder
from verimind_ai.pipeline.types import FailureDocument, FailureHit


def _signature_for(hit: FailureHit) -> str:
    """
    MVP signature:
    - normalized failure_type
    - normalized evidence text (raw_message)
    """
    raw = (hit.failure_type + "\n" + hit.raw_message).strip().lower()
    raw = re.sub(r"\s+", " ", raw)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]


def _analyze_hit(log_context: str, hit: FailureHit) -> FailureHit:
    # classification fills confidence/severity
    classified = classify(hit, raw_evidence=log_context).hit
    rooted = infer_root_cause(classified, context=log_context).hit
    fixed = recommend_fix(rooted, context=log_context).hit
    return fixed


def run_analyze(logfile: Path) -> dict:
    failures = parse_log_for_failures(logfile)
    if not failures:
        return {
            "timestamp": dt.datetime.utcnow().isoformat() + "Z",
            "input": {"logfile": str(logfile)},
            "failure": None,
            "related_failures": [],
        }

    # For analyze, we emit the top failure by heuristic severity/confidence
    # Priority: CDC/Timing/Routing/Lint/Synthesis ordering via failure_type text and confidence.
    ctx_by_hit: list[tuple[FailureHit, str]] = []
    for r in failures:
        ctx_by_hit.append((r.hit, r.raw_evidence))

    scored = []
    for hit, ctx in ctx_by_hit:
        analyzed = _analyze_hit(ctx, hit)
        conf = analyzed.confidence if analyzed.confidence is not None else 0.0
        scored.append((conf, analyzed))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[0][1]
    top_sig = _signature_for(top)

    # annotate signature
    top = FailureHit(
        raw_message=top.raw_message,
        failure_type=top.failure_type,
        severity=top.severity,
        affected_modules=top.affected_modules,
        likely_root_cause=top.likely_root_cause,
        suggested_fix=top.suggested_fix,
        confidence=top.confidence,
    )

    return {
        "timestamp": dt.datetime.utcnow().isoformat() + "Z",
        "input": {"logfile": str(logfile)},
        "failure": {
            **top.__dict__,
            "signature": top_sig,
        },
        "related_failures": [],
    }


def _iter_log_files(regression_dir: Path) -> list[Path]:
    # MVP: common log suffixes
    exts = {".log", ".txt", ".out", ".err", ".rpt"}
    files: list[Path] = []
    for p in regression_dir.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts:
            files.append(p)
    return sorted(files)


def run_triage(regression_dir: Path, report_path: Optional[Path] = None) -> dict:
    if report_path is None:
        report_path = regression_dir / "regression_report.md"

    log_files = _iter_log_files(regression_dir)

    embedder = Embedder()
    memory = SQLiteFailureMemoryStore()
    analyzed_failures = 0

    documents: list[FailureDocument] = []
    memory_matches: list[dict[str, Any]] = []

    for lf in log_files:
        parsed = parse_log_for_failures(lf)
        if not parsed:
            continue

        for pr in parsed:
            analyzed_hit = _analyze_hit(pr.raw_evidence, pr.hit)
            sig = _signature_for(analyzed_hit)

            analyzed_failures += 1

            existing = memory.get(sig)
            if existing:
                memory_matches.append(
                    {
                        "signature": sig,
                        "failure_type": analyzed_hit.failure_type,
                        "occurrences": existing.occurrences,
                        "success_rate": existing.success_rate,
                        "most_successful_fix": existing.most_successful_fix,
                    }
                )

            # Build text for embedding: include failure type + module + evidence + root cause/fix hints
            module_str = ", ".join(analyzed_hit.affected_modules) if analyzed_hit.affected_modules else "N/A"
            doc_text = "\n".join(
                [
                    f"failure_type: {analyzed_hit.failure_type}",
                    f"severity: {analyzed_hit.severity}",
                    f"affected_modules: {module_str}",
                    f"evidence: {pr.raw_evidence}",
                    f"likely_root_cause: {analyzed_hit.likely_root_cause or ''}",
                    f"suggested_fix: {analyzed_hit.suggested_fix or ''}",
                ]
            )

            documents.append(
                FailureDocument(
                    signature=sig,
                    failure_type_hint=analyzed_hit.failure_type,
                    text=doc_text,
                    hit=analyzed_hit,
                    source={"logfile": str(lf)},
                )
            )

    if not documents:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            "# VERIMIND AI - Regression Report\n\nNo known failures detected by MVP parser.\n",
            encoding="utf-8",
        )
        return {
            "timestamp": dt.datetime.utcnow().isoformat() + "Z",
            "input": {"regression_dir": str(regression_dir)},
            "analyzed_tests": 0,
            "clusters_found": 0,
            "clusters": [],
            "report_path": str(report_path),
        }

    texts = [d.text for d in documents]
    embeddings: np.ndarray = embedder.embed_texts(texts)

    clustering = cluster_failure_documents(documents, embeddings)
    clusters = clustering.clusters

    # Top memory stats: rank by occurrences
    memory_matches.sort(key=lambda m: int(m.get("occurrences", 0)), reverse=True)

    render_regression_report(
        regression_dir=regression_dir,
        clusters=clusters,
        analyzed_failures=len(documents),
        report_path=report_path,
        memory_stats=memory_matches,
    )

    # Persist memory entries for each signature as "not succeeded yet" for MVP
    # In real usage, we'd learn success from subsequent regressions or tags.
    now_iso = dt.datetime.utcnow().isoformat() + "Z"
    for d in documents:
        memory.record(
            signature=d.signature,
            failure_type=d.hit.failure_type,
            suggested_fix=d.hit.suggested_fix,
            succeeded=False,
            metadata={"source": d.source},
            last_seen_iso=now_iso,
        )

    memory.close()

    clusters_payload = [
        {
            "name": c.name,
            "label": c.label,
            "count": c.count,
            "representative_failure": c.representative_failure.__dict__ if c.representative_failure else None,
        }
        for c in clusters
    ]

    return {
        "timestamp": dt.datetime.utcnow().isoformat() + "Z",
        "input": {"regression_dir": str(regression_dir)},
        "analyzed_tests": len(documents),
        "clusters_found": len(clusters),
        "clusters": clusters_payload,
        "report_path": str(report_path),
    }


def run_report(regression_dir: Path, report_path: Optional[Path] = None) -> dict:
    # MVP: regenerate using triage extraction.
    return run_triage(regression_dir, report_path=report_path)
