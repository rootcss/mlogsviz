import gzip
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .constants import QUERY_OPS
from .models import Event

LEGACY_DURATION_RE = re.compile(r"(?P<dur>\d+)ms(?:\s|$)")
LEGACY_OP_RE = re.compile(r"\b(query|getmore|update|remove|command)\b", re.IGNORECASE)
LEGACY_OP_NS_RE = re.compile(r"\b(query|getmore|update|remove)\s+([^\s]+)", re.IGNORECASE)
LEGACY_NS_RE = re.compile(r"\b(?:query|getmore|update|remove|command)\s+([^\s]+)")
LEGACY_TS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T[^\s]+)")


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value or not isinstance(value, str):
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def parse_timestamp(raw_t: Any) -> datetime | None:
    if isinstance(raw_t, dict):
        candidate = raw_t.get("$date")
        if isinstance(candidate, dict):
            candidate = candidate.get("$numberLong")
            if candidate and str(candidate).isdigit():
                return datetime.fromtimestamp(int(candidate) / 1000, tz=timezone.utc)
        return parse_iso_datetime(candidate if isinstance(candidate, str) else None)
    if isinstance(raw_t, str):
        return parse_iso_datetime(raw_t)
    return None


def parse_int(value: Any) -> int | None:
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.lstrip("-").isdigit():
        return int(value)
    return None


def normalize_for_pattern(obj: Any) -> Any:
    if isinstance(obj, dict):
        # Preserve extended-json marker keys while redacting values.
        if "$oid" in obj:
            return {"$oid": 1}
        if "$date" in obj:
            return {"$date": 1}
        return {k: normalize_for_pattern(obj[k]) for k in sorted(obj)}
    if isinstance(obj, list):
        # Keep a compact list shape to avoid huge pattern strings.
        if not obj:
            return []
        sample = [normalize_for_pattern(v) for v in obj[:3]]
        return sample
    if isinstance(obj, bool):
        return 1 if obj else 0
    if isinstance(obj, (int, float)):
        return 1
    if isinstance(obj, str):
        if re.fullmatch(r"[0-9a-fA-F]{24}", obj):
            return {"$oid": 1}
        return 1
    if obj is None:
        return None
    return str(type(obj).__name__)


def compact_json(obj: Any) -> str:
    return json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=True)


def canonical_operation(attrs: dict[str, Any]) -> str:
    op = attrs.get("type") or attrs.get("op")
    command_name = attrs.get("commandName")
    op_norm = op.lower() if isinstance(op, str) and op else ""

    if op_norm == "command":
        if isinstance(command_name, str) and command_name:
            return command_name.lower()
        command = attrs.get("command")
        if isinstance(command, dict):
            for key in command:
                if key not in {"$db", "lsid", "$readPreference"}:
                    return str(key).lower()
        return "command"

    if op_norm:
        return op_norm
    if isinstance(command_name, str) and command_name:
        return command_name.lower()
    return "unknown"


def infer_namespace(attrs: dict[str, Any], operation: str) -> str:
    ns = attrs.get("ns") or attrs.get("namespace")
    if isinstance(ns, str) and ns:
        return ns
    command = attrs.get("command")
    if isinstance(command, dict):
        db = command.get("$db")
        if isinstance(db, str) and db:
            key_map = {
                "find": "find",
                "aggregate": "aggregate",
                "count": "count",
                "distinct": "distinct",
                "findandmodify": "findAndModify",
                "insert": "insert",
                "update": "update",
                "remove": "delete",
                "delete": "delete",
            }
            key = key_map.get(operation)
            if key and isinstance(command.get(key), str):
                return f"{db}.{command[key]}"
    return "unknown"


def choose_pattern_source(attrs: dict[str, Any], op: str) -> Any:
    command = attrs.get("command")
    if isinstance(command, dict):
        op_l = op.lower()
        # Prefer the same query predicate fields users inspect in CLI tools.
        if op_l in {"find", "query"}:
            return command.get("filter") or command.get("query")
        if op_l in {"count"}:
            return command.get("query")
        if op_l in {"update"}:
            updates = command.get("updates")
            if isinstance(updates, list) and updates:
                first = updates[0]
                if isinstance(first, dict):
                    return first.get("q") or first.get("query")
        if op_l in {"remove", "delete"}:
            deletes = command.get("deletes")
            if isinstance(deletes, list) and deletes:
                first = deletes[0]
                if isinstance(first, dict):
                    return first.get("q") or first.get("query")
        if op_l == "aggregate":
            return command.get("pipeline")
        return command
    for key in ("query", "filter", "q", "pipeline", "updates", "deletes"):
        value = attrs.get(key)
        if value is not None:
            return {key: value}
    plan_summary = attrs.get("planSummary")
    if plan_summary:
        return {"planSummary": plan_summary, "operation": op}
    return None


def parse_json_event(line: str) -> Event | None:
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        return None
    if not isinstance(record, dict):
        return None

    attrs = record.get("attr") if isinstance(record.get("attr"), dict) else {}
    ts = parse_timestamp(record.get("t"))
    component = str(record.get("c") or "UNKNOWN")
    severity = str(record.get("s") or "UNKNOWN")
    message = str(record.get("msg") or "")
    duration = parse_int(attrs.get("durationMillis"))
    operation = canonical_operation(attrs)
    namespace = infer_namespace(attrs, operation)

    allow_disk_use = attrs.get("allowDiskUse")
    if allow_disk_use is None:
        command = attrs.get("command")
        if isinstance(command, dict) and isinstance(command.get("allowDiskUse"), bool):
            allow_disk_use = command.get("allowDiskUse")

    pattern_source = choose_pattern_source(attrs, operation)
    pattern = "None" if pattern_source is None else compact_json(normalize_for_pattern(pattern_source))
    is_query_like = operation in QUERY_OPS or "slow query" in message.lower()

    return Event(
        ts=ts,
        duration_ms=duration,
        namespace=namespace,
        operation=operation,
        pattern=pattern,
        allow_disk_use=allow_disk_use if isinstance(allow_disk_use, bool) else None,
        component=component,
        severity=severity,
        message=message,
        raw=line.rstrip("\n"),
        is_query_like=is_query_like,
        parse_kind="json",
        attrs=attrs,
    )


def parse_legacy_event(line: str) -> Event | None:
    dur_match = LEGACY_DURATION_RE.search(line)
    if not dur_match:
        return None
    duration = int(dur_match.group("dur"))

    # Prefer explicit operation+namespace pairs in the body, because many
    # legacy lines include the log component "COMMAND" before the real op.
    op_ns_match = LEGACY_OP_NS_RE.search(line)
    if op_ns_match:
        operation = op_ns_match.group(1).lower()
        namespace = op_ns_match.group(2)
    else:
        op_match = LEGACY_OP_RE.search(line)
        if not op_match:
            return None
        operation = op_match.group(1).lower()
        ns_match = LEGACY_NS_RE.search(line)
        namespace = ns_match.group(1) if ns_match else "unknown"

    ts_match = LEGACY_TS_RE.search(line)
    ts = parse_iso_datetime(ts_match.group(1)) if ts_match else None

    return Event(
        ts=ts,
        duration_ms=duration,
        namespace=namespace,
        operation=operation,
        pattern="None",
        allow_disk_use=None,
        component="LEGACY",
        severity="UNKNOWN",
        message="legacy",
        raw=line.rstrip("\n"),
        is_query_like=operation in QUERY_OPS,
        parse_kind="legacy",
        attrs={},
    )


def parse_files(paths: list[Path]) -> tuple[list[Event], int, int]:
    events: list[Event] = []
    parse_errors = 0
    total_lines = 0

    for path in paths:
        opener = gzip.open if path.suffix.lower() == ".gz" else Path.open
        with opener(path, "rt", encoding="utf-8", errors="replace") as handle:
            for raw_line in handle:
                total_lines += 1
                line = raw_line.strip()
                if not line:
                    continue
                event = parse_json_event(line)
                if event is None:
                    event = parse_legacy_event(line)
                if event is None:
                    parse_errors += 1
                    continue
                events.append(event)

    return events, total_lines, parse_errors
