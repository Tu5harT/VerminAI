# VERIMIND AI

**VERIMIND AI** is a **terminal-first RTL verification failure triage and debugging assistant** for engineers after a failed regression/build.

It helps automate:
- parsing large EDA/verification logs,
- detecting failures,
- classifying failure types and severity,
- extracting likely affected modules,
- suggesting likely fixes using a local knowledge base,
- clustering similar failures across a regression using local embeddings,
- remembering recurring failure signatures across runs (SQLite memory).

> Designed to feel like an internal engineering productivity tool (not a chatbot and not a web app).

---

## 1) Install

### Editable install (recommended)
```bash
pip install -e .
```

### Or run without installing (module mode)
```bash
python -m verimind_ai.cli --help
```

---

## 2) Step-by-step: how to use it

### A) Analyze a single log file
```bash
python -m verimind_ai.cli analyze "path/to/your_log.log" --json-out "path/to/analysis.json"
```

What you get (MVP):
- Failure type + severity + confidence (heuristic)
- Likely root cause + suggested fix (local template/heuristic)
- A best-effort affected module list

### B) Triage an entire regression folder (recommended)
```bash
python -m verimind_ai.cli triage "path/to/regression_results/" --report-path "path/to/regression_report.md"
```

What you get:
- `regression_report.md` with:
  - cluster analysis (grouped similar failures)
  - representative failure types/root causes
  - suggested fix actions

### C) Regenerate/update a report
```bash
python -m verimind_ai.cli report "path/to/regression_results/" --report-path "path/to/regression_report.md"
```

---

## 3) Example commands (from this repo)

### Analyze one file
```bash
python -m verimind_ai.cli analyze "examples/generated/test_038_routing.log" --json-out "examples/generated/analysis_038.json"
```

### Triage regression logs
```bash
python -m verimind_ai.cli triage "examples/regression" --report-path "examples/regression/regression_report.md"
```

---

## 4) How it works (MVP architecture)

### Multi-agent pipeline (modular)
The implementation is organized into small agents:

1. **Parser Agent**
   - regex-based detection of likely failures
   - best-effort extraction of failure cues + affected module hints

2. **Classification Agent**
   - assigns normalized `failure_type`, `severity`, and a confidence score (heuristic)

3. **Root Cause Agent**
   - consults local knowledge base templates to generate likely root cause explanations

4. **Fix Recommender Agent**
   - generates recommended fix steps using local templates/heuristics

5. **Embeddings + Clustering (regression triage)**
   - embeddings computed locally using **sentence-transformers**
   - clustering done locally using **scikit-learn** (DBSCAN)

6. **Report Agent**
   - outputs `regression_report.md`

7. **Memory Agent**
   - persists failure signatures and historical outcomes using **SQLite**

---

## 5) Failure “memory” (SQLite)

The tool keeps a local SQLite database to remember:
- failure signatures (MVP-level hashing + cues)
- occurrences and (in future) success/failure outcomes

This is what enables “historical comparisons” across regressions.

---

## 6) Project layout

- `verimind_ai/cli.py` — Typer CLI (`analyze`, `triage`, `report`)
- `verimind_ai/pipeline/orchestrator.py` — orchestration entrypoints
- `verimind_ai/agents/*` — parser/classification/root-cause/fix/clustering/report agents
- `verimind_ai/models/embedder.py` — local embeddings
- `verimind_ai/knowledge/knowledge_base.py` — local fix/root-cause templates
- `verimind_ai/memory/sqlite_store.py` — failure memory store (SQLite)

---

## 7) Knowledge of technology & tools used (for transparency / resume)

### Concepts used
- **Log parsing & information extraction** (regex + context windowing)
- **Failure triage pipeline orchestration** (multi-stage artifacts: JSON/Markdown)
- **NLP embeddings for similarity** (local/offline)
- **Unsupervised clustering** (group similar failures for regression triage)
- **Local persistence** for “failure memory” (SQLite)
- **Systems/product thinking**: repeatable runs, artifact outputs, historical comparison

### Tools/libraries used
- **Python**
- **Typer** (CLI)
- **Rich** (CLI terminal formatting)
- **pydantic** (data validation/models where applicable)
- **sentence-transformers** (embeddings)
- **scikit-learn** (clustering)
- **NumPy** (numerical operations for ML utilities)
- **SQLite** (memory store)
- **pytest** (for future automated tests)

---

## License
MIT
python -m verimind_ai.cli triage "examples/regression" --report-path "examples/regression/regression_report.md"
python -m verimind_ai.cli analyze "examples/generated/test_038_routing.log" --json-out "examples/generated/analysis_038.json"
python -m verimind_ai.cli report "path/to/regression_results/" --report-path "path/to/regression_report.md"
