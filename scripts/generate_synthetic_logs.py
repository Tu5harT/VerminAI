from __future__ import annotations

import random
from pathlib import Path


def main() -> None:
    out_dir = Path("examples/generated")
    out_dir.mkdir(parents=True, exist_ok=True)

    # (failure_type_key, failure_type_label, severity_keywords, evidence_block)
    failure_templates = [
        (
            "cdc",
            "CDC Violation",
            ["ERROR", "violation"],
            """
[CDC] Clock domain crossing detected
asynchronous clock domains without synchronizer
ERROR: cdc violation on path u_mem/addr_q -> u_mem/addr_d
""".strip(),
        ),
        (
            "timing",
            "Timing Violation",
            ["slack", "violated"],
            """
Timing analysis report
setup violation: path delay exceeded constraint
Slack: -1.20ns (violated)
ERROR: setup violation for u_core/u_alu/u_mul
""".strip(),
        ),
        (
            "routing",
            "Routing Congestion",
            ["congestion"],
            """
Routing congestion detected
ERROR: routing congestion in region Core Region 4 (congestion score 0.93)
""".strip(),
        ),
        (
            "lint",
            "Lint / Rule Violation",
            ["lint", "violation"],
            """
Linting stage summary
ERROR: lint violation: signal width mismatch at u_top/u_if.
""".strip(),
        ),
        (
            "synth",
            "Synthesis Error",
            ["synthesis", "fatal"],
            """
Synthesis failed
ERROR: synthesis error: failed to elaborate module u_wb_cache
""".strip(),
        ),
        (
            "sim",
            "Simulation Failure",
            ["assert", "fatal"],
            """
Simulation log
FATAL: assertion failed at time 12345 ps
assertion failed: expected handshake
""".strip(),
        ),
    ]

    modules = [
        "Memory_Controller",
        "u_mem",
        "u_core",
        "u_alu",
        "u_if",
        "u_wb_cache",
        "Top",
    ]

    random.seed(42)

    # target ~60 logs
    count = 60
    for i in range(1, count + 1):
        key, label, _sev, evidence = random.choice(failure_templates)
        mod = random.choice(modules)
        # make the evidence slightly different to enable signature variation
        salt = random.randint(0, 9999)
        extra = "\nModule instance: {} #{}\n".format(mod, salt) if random.random() < 0.7 else ""

        header = """\nRun: regression_case_{case}\nSeed: {seed}\n""".format(
            case=i, seed=random.randint(1, 2_000_000)
        )

        body = evidence + extra

        # Add some noise lines
        noise_lines = [
            "INFO: compiling ...",
            "INFO: running stage ...",
            "WARNING: something happened but recovered",
        ]
        noise = "\n".join(random.sample(noise_lines, k=random.randint(1, 3)))

        log_text = header + noise + "\n" + body + "\n"

        (out_dir / f"test_{i:03d}_{key}.log").write_text(log_text, encoding="utf-8")

    print(f"Generated {count} synthetic logs under {out_dir}")


if __name__ == "__main__":
    main()

