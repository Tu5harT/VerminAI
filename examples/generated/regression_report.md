# VERIMIND AI - Regression Report

## Executive Summary
- Regression directory: `examples\generated`
- Analyzed failed tests / failure occurrences: **100**
- Clusters found: **5**

## Cluster Analysis

### Timing Violation Cluster 4

- Failures: **36**
- Failure type: `Timing Violation`
- Representative severity: `Critical`
- Likely root cause: Setup/hold slack is violated beyond timing constraints.
- Suggested fix: Review SDC constraints: clock periods, generated clocks, uncertainty, multicycle/false-paths.

**Signatures (sample):**
- `753c732d4f6d12373023`
- `e90c357ba0751cce0af7`
- `ac6f9818772859c0396f`
- `753c732d4f6d12373023`
- `e90c357ba0751cce0af7`
- ...and 31 more

### Simulation Failure Cluster 0

- Failures: **32**
- Failure type: `Simulation Failure`
- Representative severity: `Critical`

**Signatures (sample):**
- `034602bf8b257f97d4ff`
- `88cc1550b35e65cb122b`
- `034602bf8b257f97d4ff`
- `88cc1550b35e65cb122b`
- `b3ba68daecc530da98db`
- ...and 27 more

### Routing Congestion Cluster 3

- Failures: **12**
- Failure type: `Routing Congestion`
- Representative severity: `Critical`
- Likely root cause: Excessive cell density or insufficient routing resources in the impacted region.
- Suggested fix: Adjust floorplan constraints (utilization, core area, region-based constraints).

**Signatures (sample):**
- `7c0fb148dfb453e2c648`
- `7c0fb148dfb453e2c648`
- `7c0fb148dfb453e2c648`
- `7c0fb148dfb453e2c648`
- `7c0fb148dfb453e2c648`
- ...and 7 more

### Lint / Rule Violation Cluster 2

- Failures: **11**
- Failure type: `Lint / Rule Violation`
- Representative severity: `Critical`
- Likely root cause: Lint violation likely stems from width/type mismatches or unintended truncation/extension.
- Suggested fix: Inspect lint rule IDs and the exact source locations; apply the targeted fix rather than broad refactors.

**Signatures (sample):**
- `6e20ad9fc2f2bd597722`
- `6e20ad9fc2f2bd597722`
- `6e20ad9fc2f2bd597722`
- `6e20ad9fc2f2bd597722`
- `6e20ad9fc2f2bd597722`
- ...and 6 more

### CDC Violation Cluster 1

- Failures: **9**
- Failure type: `CDC Violation`
- Representative severity: `Critical`
- Likely root cause: Signal crosses asynchronous clock domains without proper synchronization.
- Suggested fix: Implement a two-stage (or multi-stage) synchronizer for single-bit control/status signals.

**Signatures (sample):**
- `59d45c649a4ee9deb0ce`
- `59d45c649a4ee9deb0ce`
- `59d45c649a4ee9deb0ce`
- `59d45c649a4ee9deb0ce`
- `59d45c649a4ee9deb0ce`
- ...and 4 more

## Historical Comparisons (Memory)

- `7c0fb148dfb453e2c648` (Routing Congestion): occurrences=60, success_rate=0.0
- `753c732d4f6d12373023` (Timing Violation): occurrences=60, success_rate=0.0
- `e90c357ba0751cce0af7` (Timing Violation): occurrences=60, success_rate=0.0
- `ac6f9818772859c0396f` (Timing Violation): occurrences=60, success_rate=0.0
- `753c732d4f6d12373023` (Timing Violation): occurrences=60, success_rate=0.0
- `e90c357ba0751cce0af7` (Timing Violation): occurrences=60, success_rate=0.0
- `ac6f9818772859c0396f` (Timing Violation): occurrences=60, success_rate=0.0
- `7c0fb148dfb453e2c648` (Routing Congestion): occurrences=60, success_rate=0.0
- `753c732d4f6d12373023` (Timing Violation): occurrences=60, success_rate=0.0
- `e90c357ba0751cce0af7` (Timing Violation): occurrences=60, success_rate=0.0

