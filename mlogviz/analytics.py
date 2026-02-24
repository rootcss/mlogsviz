import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime
import json
from typing import Any

from .constants import QUERY_SORT_MAP, SECTION_FLAGS
from .models import Event
from .util import percentile


def _as_int(value: Any) -> int | None:
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.lstrip("-").isdigit():
        return int(value)
    return None


def _find_connection_id(event: Event) -> int | None:
    value = _as_int(event.attrs.get("connectionId"))
    if value is not None:
        return value
    for source in (event.message, event.raw):
        match = re.search(r"\bconn(?:ection)?(?:Id)?[=:\s](\d+)\b", source, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def _find_remote(event: Event) -> str:
    remote = event.attrs.get("remote") or event.attrs.get("client")
    if isinstance(remote, str) and remote:
        return remote.split(":")[0]
    match = re.search(r"\b(?:from|remote)\s+([^\s]+)", event.raw, re.IGNORECASE)
    if match:
        return match.group(1).split(":")[0]
    return "unknown"


def _driver_key(event: Event) -> tuple[str, str, str]:
    md = event.attrs.get("clientMetadata")
    if not isinstance(md, dict):
        return ("unknown", "unknown", "")
    driver = md.get("driver") if isinstance(md.get("driver"), dict) else {}
    app = md.get("application") if isinstance(md.get("application"), dict) else {}
    name = str(driver.get("name") or "unknown")
    version = str(driver.get("version") or "unknown")
    app_name = str(app.get("name") or "")
    return (name, version, app_name)


def _tenant_key(namespace: str) -> str:
    if not namespace or namespace == "unknown":
        return "unknown"
    if "." not in namespace:
        return namespace
    return namespace.split(".", 1)[0]


def _event_detail(event: Event) -> str:
    if event.is_query_like:
        command = event.attrs.get("command")
        if command is not None:
            return json.dumps(command, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        for key in ("query", "filter", "q", "pipeline", "updates", "deletes"):
            value = event.attrs.get(key)
            if value is not None:
                return json.dumps({key: value}, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return event.raw


def build_experimental_sections(events: list[Event], rounding: int) -> dict[str, Any]:
    timed_query_events = [e for e in events if e.ts is not None and e.duration_ms is not None and e.is_query_like]

    # 1) Query risk score: prioritize patterns that are both slow and frequent.
    query_groups: defaultdict[tuple[str, str, str], list[int]] = defaultdict(list)
    for e in timed_query_events:
        query_groups[(e.namespace, e.operation, e.pattern)].append(int(e.duration_ms or 0))

    query_risk_rows: list[dict[str, Any]] = []
    for (namespace, operation, pattern), durations in query_groups.items():
        count = len(durations)
        p95_ms = round(percentile(durations, 95), rounding) if durations else 0
        sum_ms = sum(durations)
        risk_score = round(p95_ms * count, rounding)
        query_risk_rows.append(
            {
                "namespace": namespace,
                "operation": operation,
                "pattern": pattern,
                "count": count,
                "p95 (ms)": p95_ms,
                "sum (ms)": sum_ms,
                "riskScore": risk_score,
            }
        )
    query_risk_rows.sort(key=lambda row: (row["riskScore"], row["sum (ms)"], row["count"]), reverse=True)

    # 2) Minute regressions: compare minute-over-minute count and p95 deltas.
    minute_buckets: defaultdict[str, list[int]] = defaultdict(list)
    for e in timed_query_events:
        minute = e.ts.replace(second=0, microsecond=0).isoformat()  # type: ignore[union-attr]
        minute_buckets[minute].append(int(e.duration_ms or 0))

    minute_rows: list[dict[str, Any]] = []
    prev_count: int | None = None
    prev_p95: float | None = None
    count_spike_threshold_pct = 100.0
    p95_spike_threshold_pct = 50.0

    for minute in sorted(minute_buckets):
        durations = minute_buckets[minute]
        count = len(durations)
        p95_ms = round(percentile(durations, 95), rounding) if durations else 0

        count_delta_pct = None
        p95_delta_pct = None
        if prev_count is not None and prev_count > 0:
            count_delta_pct = round(((count - prev_count) / prev_count) * 100, 1)
        if prev_p95 is not None and prev_p95 > 0:
            p95_delta_pct = round(((p95_ms - prev_p95) / prev_p95) * 100, 1)

        reasons: list[str] = []
        if count_delta_pct is not None and count_delta_pct >= count_spike_threshold_pct:
            reasons.append(f"count +{count_delta_pct}%")
        if p95_delta_pct is not None and p95_delta_pct >= p95_spike_threshold_pct:
            reasons.append(f"p95 +{p95_delta_pct}%")

        minute_rows.append(
            {
                "minute": minute,
                "count": count,
                "p95 (ms)": p95_ms,
                "countDelta%": count_delta_pct,
                "p95Delta%": p95_delta_pct,
                "isSpike": bool(reasons),
                "spikeReason": ", ".join(reasons) if reasons else "",
            }
        )
        prev_count = count
        prev_p95 = p95_ms

    spike_count = sum(1 for row in minute_rows if row["isSpike"])

    # 3) Tenant hotspots: rank tenants by query time share and p95.
    tenant_buckets: defaultdict[str, dict[str, Any]] = defaultdict(
        lambda: {"count": 0, "sum_ms": 0, "durations": [], "namespaces": set()}
    )
    total_query_count = len(timed_query_events)
    total_query_duration = sum(int(e.duration_ms or 0) for e in timed_query_events)

    for e in timed_query_events:
        tenant = _tenant_key(e.namespace)
        bucket = tenant_buckets[tenant]
        bucket["count"] += 1
        bucket["sum_ms"] += int(e.duration_ms or 0)
        bucket["durations"].append(int(e.duration_ms or 0))
        bucket["namespaces"].add(e.namespace)

    tenant_rows: list[dict[str, Any]] = []
    for tenant, bucket in tenant_buckets.items():
        count = int(bucket["count"])
        sum_ms = int(bucket["sum_ms"])
        durations = list(bucket["durations"])
        tenant_rows.append(
            {
                "tenant": tenant,
                "timedEvents": count,
                "namespaces": len(bucket["namespaces"]),
                "avg (ms)": round(sum_ms / count, rounding) if count else 0,
                "p95 (ms)": round(percentile(durations, 95), rounding) if durations else 0,
                "sum (ms)": sum_ms,
                "countShare%": round((count / total_query_count) * 100, 2) if total_query_count else 0,
                "durationShare%": round((sum_ms / total_query_duration) * 100, 2) if total_query_duration else 0,
            }
        )
    tenant_rows.sort(key=lambda row: (row["durationShare%"], row["timedEvents"]), reverse=True)

    return {
        "queryRisk": {"rows": query_risk_rows[:500]},
        "minuteRegressions": {
            "summary": {
                "minutes analyzed": len(minute_rows),
                "spike minutes": spike_count,
                "count spike threshold (%)": count_spike_threshold_pct,
                "p95 spike threshold (%)": p95_spike_threshold_pct,
            },
            "rows": minute_rows[:1000],
        },
        "tenantHotspots": {
            "summary": {
                "total query events": total_query_count,
                "total query time (ms)": total_query_duration,
                "tenants": len(tenant_rows),
            },
            "rows": tenant_rows[:500],
        },
    }


def build_log_info_sections(events: list[Event], rounding: int, query_sort: str, tsort: str, parse_errors: int) -> dict[str, Any]:
    timed = [e for e in events if e.duration_ms is not None]

    connection_open_rows: list[dict[str, Any]] = []
    connection_close_rows: list[dict[str, Any]] = []
    connection_open_by_id: dict[int, tuple[datetime, str, tuple[str, str, str]]] = {}

    by_ip_opened: Counter[str] = Counter()
    by_ip_closed: Counter[str] = Counter()
    by_ip_durations_sec: defaultdict[str, list[float]] = defaultdict(list)

    overall_durations_sec: list[float] = []
    socket_exceptions = 0

    client_ip_counts: defaultdict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)

    cursor_events: list[Event] = []
    distinct_counts: Counter[str] = Counter()
    restarts: list[dict[str, Any]] = []

    rs_hosts: set[str] = set()
    rs_set_names: set[str] = set()
    rs_members: set[str] = set()
    rsstate_rows: list[dict[str, Any]] = []

    sharding_rows: list[dict[str, Any]] = []
    storage_rows: list[dict[str, Any]] = []
    transaction_rows: list[dict[str, Any]] = []

    for e in events:
        msg_l = e.message.lower()
        distinct_counts[e.message or "(empty)"] += 1

        conn_id = _find_connection_id(e)
        remote_ip = _find_remote(e)
        drv_key = _driver_key(e)

        if remote_ip != "unknown" and drv_key[0] != "unknown":
            client_ip_counts[drv_key][remote_ip] += 1

        if "socket exception" in msg_l:
            socket_exceptions += 1

        if "connection accepted" in msg_l or "accepted connection" in msg_l:
            connection_open_rows.append(
                {
                    "ts": e.ts.isoformat() if e.ts else None,
                    "connectionId": conn_id,
                    "remote": remote_ip,
                    "message": e.message,
                }
            )
            by_ip_opened[remote_ip] += 1
            if conn_id is not None and e.ts is not None:
                connection_open_by_id[conn_id] = (e.ts, remote_ip, drv_key)

        if "connection ended" in msg_l or "end connection" in msg_l or "closed connection" in msg_l:
            duration_sec = None
            if conn_id is not None and e.ts is not None and conn_id in connection_open_by_id:
                opened_at, opened_ip, _ = connection_open_by_id[conn_id]
                duration_sec = max(0.0, (e.ts - opened_at).total_seconds())
                overall_durations_sec.append(duration_sec)
                by_ip_durations_sec[opened_ip].append(duration_sec)
                by_ip_closed[opened_ip] += 1
            else:
                by_ip_closed[remote_ip] += 1

            connection_close_rows.append(
                {
                    "ts": e.ts.isoformat() if e.ts else None,
                    "connectionId": conn_id,
                    "durationSec": duration_sec,
                    "remote": remote_ip,
                    "message": e.message,
                }
            )

        if e.operation == "getmore" or "cursor" in msg_l:
            cursor_events.append(e)

        if "mongodb starting" in msg_l or "db version" in msg_l or "mongod startup" in msg_l:
            restarts.append({"ts": e.ts.isoformat() if e.ts else None, "message": e.message, "raw": e.raw[:300]})

        for key in ("setName", "replSetName"):
            value = e.attrs.get(key)
            if isinstance(value, str) and value:
                rs_set_names.add(value)
        for key in ("host", "hostname"):
            value = e.attrs.get(key)
            if isinstance(value, str) and value:
                rs_hosts.add(value)
        member = e.attrs.get("member")
        if isinstance(member, str) and member:
            rs_members.add(member)

        if e.component.upper().startswith("REPL") and ("state" in msg_l or e.attrs.get("newState") is not None):
            rsstate_rows.append(
                {
                    "ts": e.ts.isoformat() if e.ts else None,
                    "host": str(e.attrs.get("host") or "unknown"),
                    "state": str(e.attrs.get("newState") or e.attrs.get("state") or "unknown"),
                    "message": e.message,
                }
            )

        shard_marked = "SHARD" in e.component.upper() or "migration" in msg_l or "chunk" in msg_l or "balancer" in msg_l
        if shard_marked:
            sharding_rows.append(
                {
                    "ts": e.ts.isoformat() if e.ts else None,
                    "severity": e.severity,
                    "component": e.component,
                    "message": e.message,
                    "isError": e.severity in {"E", "F", "W"},
                    "isMigration": "migration" in msg_l or "chunk" in msg_l,
                }
            )

        storage = e.attrs.get("storage") if isinstance(e.attrs.get("storage"), dict) else {}
        bytes_read = storage.get("data", {}).get("bytesRead") if isinstance(storage.get("data"), dict) else None
        bytes_written = storage.get("data", {}).get("bytesWritten") if isinstance(storage.get("data"), dict) else None
        time_read = storage.get("timeReadingMicros")
        time_write = storage.get("timeWritingMicros")

        if e.operation in {"insert", "update"} and any(v is not None for v in (bytes_read, bytes_written, time_read, time_write)):
            storage_rows.append(
                {
                    "namespace": e.namespace,
                    "operation": e.operation,
                    "bytesRead": bytes_read,
                    "bytesWritten": bytes_written,
                    "timeReadingMicros": time_read,
                    "timeWritingMicros": time_write,
                }
            )

        if "transaction" in msg_l or "TXN" in e.component.upper() or e.operation in {"committransaction", "aborttransaction"}:
            transaction_rows.append(
                {
                    "DATETIME": e.ts.isoformat() if e.ts else None,
                    "TXNNUMBER": e.attrs.get("txnNumber"),
                    "AUTOCOMMIT": e.attrs.get("autocommit"),
                    "READCONCERN": (e.attrs.get("readConcern", {}).get("level") if isinstance(e.attrs.get("readConcern"), dict) else None),
                    "TIMEACTIVEMICROS": e.attrs.get("timeActiveMicros"),
                    "TIMEINACTIVEMICROS": e.attrs.get("timeInactiveMicros"),
                    "DURATION": e.duration_ms,
                }
            )

    query_events = [e for e in events if e.is_query_like]
    groups: dict[tuple[str, str, str, bool | None], list[Event]] = defaultdict(list)
    for e in query_events:
        groups[(e.namespace, e.operation, e.pattern, e.allow_disk_use)].append(e)

    query_rows = []
    for (namespace, operation, pattern, allow_disk_use), group in groups.items():
        durations = [ev.duration_ms for ev in group if ev.duration_ms is not None]
        count = len(group)
        total = sum(durations) if durations else 0
        query_rows.append(
            {
                "namespace": namespace,
                "operation": operation,
                "pattern": pattern,
                "count": count,
                "min (ms)": min(durations) if durations else 0,
                "max (ms)": max(durations) if durations else 0,
                "95%-ile (ms)": round(percentile(durations, 95), rounding) if durations else 0,
                "sum (ms)": total,
                "mean (ms)": round(total / count, rounding) if durations else 0,
                "allowDiskUse": "None" if allow_disk_use is None else str(allow_disk_use),
            }
        )

    sort_key = QUERY_SORT_MAP.get(query_sort, "sum")
    sort_key_map = {
        "namespace": "namespace",
        "pattern": "pattern",
        "count": "count",
        "min": "min (ms)",
        "max": "max (ms)",
        "p95": "95%-ile (ms)",
        "sum": "sum (ms)",
        "mean": "mean (ms)",
    }
    actual_sort = sort_key_map.get(sort_key, "sum (ms)")
    reverse = actual_sort not in {"namespace", "pattern"}
    query_rows.sort(key=lambda row: row.get(actual_sort, 0), reverse=reverse)

    clients_rows = []
    for (driver, version, app), ip_counter in sorted(client_ip_counts.items(), key=lambda item: sum(item[1].values()), reverse=True):
        ips = [
            {"ip": ip, "connections": c}
            for ip, c in ip_counter.most_common()
        ]
        clients_rows.append(
            {
                "Driver": driver,
                "Version": version,
                "App": app or None,
                "IPs": ips,
                "IPCount": len(ips),
            }
        )

    connection_ip_rows = []
    all_ips = sorted(set(by_ip_opened) | set(by_ip_closed))
    for ip in all_ips:
        durs = by_ip_durations_sec.get(ip, [])
        connection_ip_rows.append(
            {
                "ip": ip,
                "opened": by_ip_opened.get(ip, 0),
                "closed": by_ip_closed.get(ip, 0),
                "dur-avg(s)": round(statistics.mean(durs), 0) if durs else 0,
                "dur-min(s)": round(min(durs), 0) if durs else 0,
                "dur-max(s)": round(max(durs), 0) if durs else 0,
            }
        )
    connection_ip_rows.sort(key=lambda r: (r["opened"] + r["closed"]), reverse=True)

    timed_sorted = sorted((e for e in timed if e.duration_ms is not None), key=lambda e: e.duration_ms or 0, reverse=True)

    return {
        "clients": clients_rows,
        "connections": {
            "summary": {
                "total opened": len(connection_open_rows),
                "total closed": len(connection_close_rows),
                "no unique IPs": len(all_ips),
                "socket exceptions": socket_exceptions,
                "overall average connection duration(s)": statistics.mean(overall_durations_sec) if overall_durations_sec else 0,
                "overall minimum connection duration(s)": min(overall_durations_sec) if overall_durations_sec else 0,
                "overall maximum connection duration(s)": max(overall_durations_sec) if overall_durations_sec else 0,
            },
            "by_ip": connection_ip_rows,
            "opened": connection_open_rows[:500],
            "closed": connection_close_rows[:500],
        },
        "connstats": {
            "count": len(overall_durations_sec),
            "min": min(overall_durations_sec) if overall_durations_sec else 0,
            "max": max(overall_durations_sec) if overall_durations_sec else 0,
            "avg": round(statistics.mean(overall_durations_sec), rounding) if overall_durations_sec else 0,
            "p95": round(percentile([int(x * 1000) for x in overall_durations_sec], 95) / 1000, rounding) if overall_durations_sec else 0,
        },
        "cursors": {
            "count": len(cursor_events),
            "rows": [
                {
                    "ts": e.ts.isoformat() if e.ts else None,
                    "namespace": e.namespace,
                    "operation": e.operation,
                    "duration": e.duration_ms,
                    "message": e.message,
                }
                for e in cursor_events[:400]
            ],
        },
        "distinct": {
            "rows": [{"count": c, "message": m} for m, c in distinct_counts.most_common(500)],
            "unmatched": parse_errors,
        },
        "queries": query_rows[:500],
        "restarts": restarts,
        "rsinfo": {
            "setNames": sorted(rs_set_names),
            "hosts": sorted(rs_hosts),
            "members": sorted(rs_members),
        },
        "rsstate": rsstate_rows[:500],
        "sharding": {
            "all": sharding_rows[:600],
            "errors": [r for r in sharding_rows if r["isError"]][:600],
            "migrations": [r for r in sharding_rows if r["isMigration"]][:600],
        },
        "storagestats": storage_rows[:600],
        "transactions": transaction_rows[:600],
        "tsort": {
            "mode": tsort,
            "rows": [
                {
                    "ts": e.ts.isoformat() if e.ts else None,
                    "duration": e.duration_ms,
                    "namespace": e.namespace,
                    "operation": e.operation,
                    "component": e.component,
                    "message": e.message,
                    "raw": e.raw[:340],
                }
                for e in timed_sorted[:300]
            ],
        },
    }


def summarize(events: list[Event], total_lines: int, parse_errors: int, args: Any) -> dict[str, Any]:
    with_ts = [e for e in events if e.ts is not None]
    timed = [e for e in events if e.duration_ms is not None and e.ts is not None]
    durations = [e.duration_ms for e in timed if e.duration_ms is not None]

    start = min((e.ts for e in with_ts), default=None)
    end = max((e.ts for e in with_ts), default=None)

    severity_counts = Counter(e.severity for e in events)
    component_counts = Counter(e.component for e in events)
    namespace_counts = Counter(e.namespace for e in timed)
    operation_counts = Counter(e.operation for e in timed)

    buckets: dict[str, dict[str, int]] = defaultdict(lambda: {"count": 0, "sumDuration": 0})
    for e in timed:
        minute = e.ts.replace(second=0, microsecond=0).isoformat()  # type: ignore[union-attr]
        buckets[minute]["count"] += 1
        buckets[minute]["sumDuration"] += int(e.duration_ms or 0)

    selected = SECTION_FLAGS.copy()
    experimental = build_experimental_sections(events, args.rounding)

    return {
        "meta": {
            "totalLines": total_lines,
            "parsedEvents": len(events),
            "parseErrors": parse_errors,
            "jsonEvents": sum(1 for e in events if e.parse_kind == "json"),
            "legacyEvents": sum(1 for e in events if e.parse_kind == "legacy"),
            "start": start.isoformat() if start else None,
            "end": end.isoformat() if end else None,
            "timedEvents": len(timed),
            "slowOps100ms": sum(1 for e in timed if (e.duration_ms or 0) >= 100),
            "durationMean": round(statistics.mean(durations), 2) if durations else 0,
            "durationP95": round(percentile(durations, 95), 1) if durations else 0,
            "selectedSections": selected,
            "sort": args.sort,
            "rounding": args.rounding,
            "tsort": args.tsort,
            "debug": bool(args.debug),
            "verbose": bool(args.verbose),
            "date format": "iso8601-local",
            "timezone": "UTC",
            "length": total_lines,
            "binary": "unknown",
            "version": ">= 3.0 (iso8601 format, level, component)",
            "storage": "unknown",
        },
        "severityCounts": dict(severity_counts.most_common()),
        "componentCounts": dict(component_counts.most_common()),
        "topNamespaces": [{"key": k, "count": v} for k, v in namespace_counts.most_common(20)],
        "topOperations": [{"key": k, "count": v} for k, v in operation_counts.most_common(20)],
        "scatter": [
            {
                "id": i,
                "ts": e.ts.isoformat(),
                "duration": e.duration_ms,
                "namespace": e.namespace,
                "operation": e.operation,
                "pattern": e.pattern,
                "component": e.component,
                "message": e.message,
                "detail": _event_detail(e),
            }
            for i, e in enumerate(timed)
        ],
        "throughput": [
            {
                "minute": minute,
                "count": bucket["count"],
                "avgDuration": round(bucket["sumDuration"] / bucket["count"], 2),
            }
            for minute, bucket in sorted(buckets.items())
        ],
        "experimental": experimental,
        "logInfo": build_log_info_sections(events, args.rounding, args.sort, args.tsort, parse_errors),
    }
