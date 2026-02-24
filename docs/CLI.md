# CLI Reference

## Install

Install a globally available binary:

```bash
uv tool install .
```

Then run from anywhere:

```bash
mlogviz --help
```

## Command

```bash
mlogviz [options] logfile [logfile ...]
```

Accepted input extensions:

- `.log`
- `.log.gz` (gzip, auto-detected)

## Common options

- `-o, --output`: output HTML path
- `--open / --no-open`: open browser after generation
- `--sort {namespace,pattern,count,min,max,mean,95%,sum}`
- `--rounding {0,1,2,3,4}`
- `--tsort {duration}`

## Section flags

- `--clients`
- `--connections`
- `--connstats`
- `--cursors`
- `--distinct`
- `--queries`
- `--restarts`
- `--rsinfo`
- `--rsstate`
- `--sharding`
- `--errors`
- `--migrations`
- `--storagestats`
- `--transactions`

Behavior notes:

- The UI always shows all subtabs; these flags are accepted for compatibility.
- Tabs with no rows remain visible but disabled.
- Column header click toggles sorting direction.
