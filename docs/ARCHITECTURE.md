# Architecture

## Pipeline

1. CLI (`mlogviz/cli.py`) parses args and file paths.
2. Parser (`mlogviz/parser.py`) reads `.log` and `.log.gz` files and emits `Event` records.
3. Analytics (`mlogviz/analytics.py`) aggregates events into report sections.
4. Renderer (`mlogviz/report.py`) builds self-contained HTML/JS.
5. CLI writes output and optionally opens browser.

## Layer boundaries

- Parser has no UI logic.
- Analytics has no file-system side effects.
- Renderer consumes precomputed data and does not parse logs.

## Report model

Top-level object includes:

- `meta`
- `logInfo` sections
- `experimental` sections
- `scatter`
- `throughput`

All tab behavior in the UI is driven by this object:

- subtabs are always rendered
- sections with no rows are marked disabled
- tables support filter + header-click sorting
