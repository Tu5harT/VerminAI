from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from verimind_ai.pipeline.orchestrator import run_analyze, run_report, run_triage

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def analyze(
    logfile: Path = typer.Argument(..., exists=True, dir_okay=False),
    json_out: Optional[Path] = typer.Option(None, "--json-out", help="Write JSON details to a file."),
):
    """
    Analyze a single simulation/verification/synthesis/timing/routing/lint/CDC log and emit a triage summary.
    """
    result = run_analyze(logfile)
    _print_analysis(result)
    if json_out:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(json.dumps(result, indent=2), encoding="utf-8")


@app.command()
def triage(
    regression_dir: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
    report_path: Optional[Path] = typer.Option(
        None, "--report-path", help="Write regression_report.md to this path (default: regression_dir/regression_report.md)."
    ),
):
    """
    Scan a regression results directory, cluster similar failures, and generate regression_report.md.
    """
    result = run_triage(regression_dir, report_path=report_path)
    _print_regression(result)
    # Report file is created by pipeline; result also includes stats.


@app.command()
def report(
    regression_dir: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True),
    report_path: Optional[Path] = typer.Option(None, "--report-path", help="Override report path."),
):
    """
    Generate (or update) a regression markdown report from previously extracted artifacts in regression_dir.
    """
    result = run_report(regression_dir, report_path=report_path)
    _print_regression(result)


def _print_analysis(result: dict) -> None:
    console.rule("[bold cyan]VERIMIND AI - Analyze")
    failure = result.get("failure")
    if not failure:
        console.print("[yellow]No failures detected.[/yellow]")
        return

    console.print(f"[bold]Failure Type:[/bold] {failure.get('type','Unknown')}")
    console.print(f"[bold]Severity:[/bold] {failure.get('severity','Unknown')}")

    conf = failure.get("confidence")
    if conf is not None:
        console.print(f"[bold]Confidence:[/bold] {conf}%")

    module = failure.get("affected_module")
    if module:
        console.print(f"[bold]Affected Module:[/bold] {module}")

    root = failure.get("likely_root_cause")
    if root:
        console.print(f"[bold]Likely Root Cause:[/bold] {root}")

    fix = failure.get("suggested_fix")
    if fix:
        console.print(f"[bold]Suggested Fix:[/bold] {fix}")

    related = result.get("related_failures", [])
    if related:
        console.print(f"[bold]Related Failures:[/bold] {len(related)}")


def _print_regression(result: dict) -> None:
    console.rule("[bold cyan]VERIMIND AI - Triage/Report")
    console.print(f"[bold]Analyzed:[/bold] {result.get('analyzed_tests','?')} failed tests")
    console.print(f"[bold]Clusters Found:[/bold] {result.get('clusters_found','?')}")
    clusters = result.get("clusters", [])
    for c in clusters:
        console.print(f"- [bold]{c.get('name','Cluster')}:[/bold] {c.get('count','?')} failures")


if __name__ == "__main__":
    app()
