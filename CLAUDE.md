# CLAUDE.md

Instructions for Claude-based coding workflows in this repository.

## Project intent

`mlogviz` provides structured MongoDB log analysis and a browser-native inspection experience.

## How to work safely

1. Keep changes localized to one layer when possible.
2. Update docs when changing schema/flags/UI behavior.
3. Avoid broad refactors that mix parser and renderer logic in one commit.
4. Preserve output fields used by `report.py` when changing `analytics.py`.

## Coding standards

- Python 3.10+
- Type hints for public functions and data structures
- Small pure functions over large monolith functions
- Clear naming for section-specific transformations

## Testing expectations

- Required on every change: `uv run pytest -q`
- Compile check: `uv run python -m py_compile ...`
- Functional check: run CLI on `.log` and `.log.gz` sample inputs and generate report.
- UI check: ensure sortable headers and disabled-empty tabs still behave correctly.

## If you add a new section

- Add constants/labels in `mlogviz/constants.py`
- Add data shaping in `mlogviz/analytics.py`
- Add tab render and empty-state in `mlogviz/report.py`
- Document it in `docs/DATA_CONTRACTS.md` and `docs/CLI.md`
