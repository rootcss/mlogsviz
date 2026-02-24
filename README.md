# mlogviz

`mlogviz` is a standalone MongoDB log analysis project that parses server logs and produces an interactive browser report.

## Features

- Multi-section `Log Info` analysis:
  - `clients`, `connections`, `connstats`, `cursors`, `distinct`, `queries`, `restarts`, `rsinfo`, `rsstate`, `sharding`, `errors`, `migrations`, `storagestats`, `transactions`, `tsort`
- Interactive tables:
  - filter rows
  - click column headers to sort and reverse sort
- Visuals:
  - timed operation scatter plot
  - per-minute throughput chart
- Multi-log input support (`logfile [logfile ...]`)
- Self-contained HTML output (no external JS/CSS)

## Installation

### Run directly from source

```bash
python3 mlogviz.py --help
```

### Install as a local CLI

```bash
cd mongo-logs-viz
uv sync
uv run mlogviz --help
```

## Quick start

```bash
python3 mlogviz.py \
  /path/to/mongodb.log \
  --output /path/to/report.html
```

Disable browser auto-open:

```bash
python3 mlogviz.py \
  /path/to/mongodb.log \
  --no-open
```

## Project layout

- `mlogviz.py`: executable entrypoint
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
- [Agent Guide](AGENTS.md)
- [Claude Guide](CLAUDE.md)
