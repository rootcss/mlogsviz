from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class Event:
    ts: datetime | None
    duration_ms: int | None
    namespace: str
    operation: str
    pattern: str
    allow_disk_use: bool | None
    component: str
    severity: str
    message: str
    raw: str
    is_query_like: bool
    parse_kind: str
    attrs: dict[str, Any]
