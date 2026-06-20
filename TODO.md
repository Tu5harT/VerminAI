# VERIMIND AI - TODO

## MVP (now implemented)
- [x] Terminal-first CLI:
  - [x] `verimind analyze <logfile>`
  - [x] `verimind triage <regression_dir>`
- [x] Multi-agent pipeline (MVP modules):
  - [x] Parser Agent (regex-based failure detection + module hints)
  - [x] Classification Agent (type/severity/confidence heuristics)
  - [x] Root Cause Agent (knowledge-base template hints)
  - [x] Fix Recommender Agent (knowledge-base template hints)
  - [x] Embeddings (sentence-transformers)
  - [x] Clustering (sklearn DBSCAN)
  - [x] Report Agent (markdown regression_report.md)
  - [x] Failure Memory Store (SQLite signatures, occurrences, most-successful fix placeholder)

## Next upgrades (product-grade)
- [ ] Add robust log indexing:
  - [ ] Per-tool (VCS/Lint/CDC/STA/Routing) dedicated parsers
  - [ ] Parse endpoints, clocks, slack values, violation counts, file/line
- [ ] Failure signature improvements:
  - [ ] Incorporate normalized message templates + module path hashing
  - [ ] Separate “signature” vs “symptom” vs “root-cause signature”
- [ ] Root-cause reasoning:
  - [ ] Extract constraint context (SDC clocks, uncertainties, multicycle, false paths)
  - [ ] Extract CDC crossing type (async/sync/reset, handshake vs level)
- [ ] Fix recommendation confidence:
  - [ ] Evidence-based confidence scoring (e.g., keyword grounding)
  - [ ] Rank fixes by historical success rate from memory
- [ ] Memory learning:
  - [ ] Provide “regression succeeded” input (tag/manifest) to mark successes
  - [ ] Update most-successful fix based on actual outcomes
- [ ] Regression report quality:
  - [ ] Cluster dominance summary (top root causes)
  - [ ] Per-cluster “common patterns” and “delta vs last run”
  - [ ] Generate JSON artifact for downstream dashboards
- [ ] Quality & testing:
  - [ ] Unit tests for parsers/signatures/clustering
  - [ ] Golden log fixtures in `examples/`
