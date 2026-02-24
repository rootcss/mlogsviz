# Data Contracts

This document describes the expected shape produced by `mlogviz/analytics.py`.

## `meta`

Required fields include:

- `totalLines`, `parsedEvents`, `parseErrors`
- `start`, `end`, `timedEvents`
- `sort`, `rounding`, `tsort`

## `logInfo`

Required keys:

- `clients`
- `connections`
- `connstats`
- `cursors`
- `distinct`
- `queries`
- `restarts`
- `rsinfo`
- `rsstate`
- `sharding`
- `storagestats`
- `transactions`
- `tsort`

Renderer expects these keys even when sections are empty.

Notes:

- `errors` and `migrations` tabs are virtual sections rendered from `logInfo.sharding.errors` and `logInfo.sharding.migrations`.
- Empty sections still exist in the payload so the UI can render disabled tabs.

## Visual data

- `scatter`: list of timed operation points
- `throughput`: per-minute aggregate rows

## `experimental`

Additive insights payload:

- `queryRisk.rows`: grouped query risk ranking (`riskScore`, p95, frequency, total time)
- `minuteRegressions.summary`, `minuteRegressions.rows`: minute-level p95/count deltas and spike markers
- `tenantHotspots.summary`, `tenantHotspots.rows`: tenant-level query load and latency share
