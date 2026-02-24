VERSION = "0.4.0"

QUERY_OPS = {
    "query",
    "getmore",
    "update",
    "remove",
    "count",
    "findandmodify",
    "geonear",
    "find",
    "aggregate",
}

QUERY_SORT_MAP = {
    "namespace": "namespace",
    "pattern": "pattern",
    "count": "count",
    "min": "min",
    "max": "max",
    "mean": "mean",
    "95%": "p95",
    "sum": "sum",
}

SECTION_FLAGS = [
    "clients",
    "connections",
    "connstats",
    "cursors",
    "distinct",
    "queries",
    "restarts",
    "rsinfo",
    "rsstate",
    "sharding",
    "errors",
    "migrations",
    "storagestats",
    "transactions",
    "tsort",
]
