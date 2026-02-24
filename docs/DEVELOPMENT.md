# Development Guide

## Setup

```bash
uv sync --extra dev
```

## Local checks

```bash
uv run python -m py_compile mlogviz/*.py
uv run mlogviz /path/to/logfile.log --no-open -o ./out/mlogviz-report.html
uv run mlogviz /path/to/logfile.log.gz --no-open -o ./out/mlogviz-report-gz.html
uv run pytest -q
```

## Change workflow

1. Update parser/analytics/renderer in isolation.
2. Re-run compile check.
3. Generate a report from a realistic or synthetic log.
4. If UI changed (`mlogviz/report.py`), regenerate `demo/demo-report.html`.
5. Run tests: `uv run pytest -q` (required for every change, including docs/config updates).
6. Update docs if schema/CLI/UI changed.
