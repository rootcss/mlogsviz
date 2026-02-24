# Testing

## Principles

- Use only synthetic fixtures generated from scratch.
- Do not copy production log values, names, identifiers, addresses, query patterns, or query shapes.
- Keep fixtures small and deterministic.

## Run tests

```bash
uv sync --extra dev
uv run pytest -q
```

## Test coverage

- `tests/test_parser.py`
  - JSON/logv2 parsing
  - legacy line parsing
  - `.log.gz` input handling via `parse_files`
  - parse error accounting
- `tests/test_analytics.py`
  - section schema generation
  - key summary metrics
- `tests/test_report.py`
  - UI markup expectations
  - header-click sorting affordance
  - disabled-tab behavior hooks

## Privacy

All fixtures in `tests/` are synthetic and contain randomized values/shapes with no copied PII.
