# VERIMIND AI - Regression Report

## Executive Summary
- Regression directory: `examples\regression`
- Analyzed failed tests / failure occurrences: **4**
- Clusters found: **1**

## Cluster Analysis

### CDC Violation Cluster 0

- Failures: **4**
- Failure type: `CDC Violation`
- Representative severity: `Critical`
- Likely root cause: Signal crosses asynchronous clock domains without proper synchronization.
- Suggested fix: Implement a two-stage (or multi-stage) synchronizer for single-bit control/status signals.

**Signatures (sample):**
- `c203283442f946a267d4`
- `13459d227fe8718fe3ce`
- `89350a30199b7c57d3c3`
- `e0725b86ba582854dfcb`

## Historical Comparisons (Memory)

- `c203283442f946a267d4` (CDC Violation): occurrences=3, success_rate=0.0
- `13459d227fe8718fe3ce` (CDC Violation): occurrences=3, success_rate=0.0
- `89350a30199b7c57d3c3` (Timing Violation): occurrences=3, success_rate=0.0
- `e0725b86ba582854dfcb` (Timing Violation): occurrences=3, success_rate=0.0

