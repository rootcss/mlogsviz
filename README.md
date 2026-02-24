# mlogviz

`mlogviz` is a standalone MongoDB log analysis project that parses server logs and produces an interactive browser report.

## Features

- Input support:
  - plain text logs: `.log`
  - gzip-compressed logs: `.log.gz` (auto-detected by extension)
- Multi-section `Log Info` analysis:
  - `clients`, `connections`, `connstats`, `cursors`, `distinct`, `queries`, `restarts`, `rsinfo`, `rsstate`, `sharding`, `errors`, `migrations`, `storagestats`, `transactions`, `tsort`
- Interactive tables:
  - filter rows
  - click column headers to sort and reverse sort
  - numeric-aware sorting across all sections
- Visuals:
  - timed operation scatter plot
  - per-minute throughput chart
- Multi-log input support (`logfile [logfile ...]`)
- Self-contained HTML output (no external JS/CSS)
- All sub-tabs are always shown; tabs without data are visible but disabled.

## Installation

### Install as a global CLI (recommended)

```bash
uv tool install .
mlogviz --version
mlogviz --help
```

This installs the `mlogviz` binary on your `PATH`, so you can run it from any directory.

Alternative with `pipx`:

```bash
pipx install .
mlogviz --version
mlogviz --help
```

### Local development setup

```bash
uv sync --extra dev
uv run mlogviz --help
```

## Quick start

```bash
uv run mlogviz \
  /path/to/mongodb.log (or /path/to/mongodb.log.gz) \
  --output /path/to/report.html
```

Disable browser auto-open:

```bash
uv run mlogviz \
  /path/to/mongodb.log \
  --no-open
```

## Demo screenshots

![Demo report overview](demo/readme1.png)

![Demo report insights](demo/readme2.png)

## Project layout

- `mlogviz.py`: executable entrypoint
- `mlogviz/__main__.py`: module entrypoint (`python -m mlogviz`)
- `mlogviz/cli.py`: CLI parsing and orchestration
- `mlogviz/parser.py`: log line parsing
- `mlogviz/analytics.py`: section computations
- `mlogviz/report.py`: HTML renderer and UI behavior
- `mlogviz/models.py`: data models
- `mlogviz/constants.py`: constants and section registry
- `mlogviz/util.py`: shared helpers

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [CLI Reference](docs/CLI.md)
- [Data Contracts](docs/DATA_CONTRACTS.md)
- [Development Guide](docs/DEVELOPMENT.md)
- [Testing Guide](docs/TESTING.md)
- [Demo Assets](docs/DEMO.md)
- [Agent Guide](AGENTS.md)
- [Claude Guide](CLAUDE.md)
