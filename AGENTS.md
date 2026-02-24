# AGENTS.md

This file defines implementation guidance for coding agents working in this repository.

## Scope

- Project name: `mlogviz`
- Goal: parse MongoDB server logs and produce an interactive HTML report.
- Do not introduce dependencies on external visualization frameworks unless explicitly requested.

## Engineering rules

- Keep parsing, analytics, and rendering concerns separated by module boundary.
- Preserve CLI compatibility for existing flags unless the user asks to break it.
- Prefer deterministic output schemas in `analytics.py` to keep the UI stable.
- Keep renderer output self-contained (single HTML artifact).
- Use ASCII by default in source files.

## Module boundaries

- `mlogviz/parser.py`: parse lines into normalized `Event` objects.
- `mlogviz/analytics.py`: compute report data model from `Event[]`.
- `mlogviz/report.py`: convert report data model to HTML string.
- `mlogviz/cli.py`: argument parsing, file I/O orchestration, browser open.

## Validation checklist

- `uv run python -m py_compile mlogviz/*.py`
- `uv run pytest -q` (required after every change, including docs/config updates)
- Run CLI on a `.log` and a `.log.gz` input with `--no-open`.
- If UI/HTML/CSS/JS changed in `mlogviz/report.py`, regenerate demo page:
  - `uv run mlogviz demo/demo.log --no-open --output demo/demo-report.html`
- Verify generated report has:
  - all Log Info subtabs visible
  - empty-data tabs disabled
  - header-click sorting and filtering functional

## Non-goals

- No references to external legacy project names in docs or UI.
- Do not rely on network calls during runtime.
