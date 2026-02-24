import gzip
from pathlib import Path

from mlogviz.parser import parse_json_event, parse_legacy_event, parse_files


def test_parse_json_event_extracts_shape_and_namespace() -> None:
    line = (
        '{"t":{"$date":"2026-02-24T00:00:01.000Z"},"s":"I","c":"COMMAND","msg":"Slow query",'
        '"attr":{"type":"command","commandName":"update","ns":"tenantA.collectionX",'
        '"command":{"update":"collectionX","updates":[{"q":{"orgId":"507f1f77bcf86cd799439011","enabled":true}}],"$db":"tenantA"},'
        '"durationMillis":321}}'
    )

    event = parse_json_event(line)

    assert event is not None
    assert event.namespace == "tenantA.collectionX"
    assert event.operation == "update"
    assert event.duration_ms == 321
    assert '"$oid":1' in event.pattern


def test_parse_legacy_event_parses_duration_and_op() -> None:
    line = "2026-02-24T00:01:30.000+00:00 I COMMAND [conn42] query app.orders query: { find: \"orders\" } 230ms"
    event = parse_legacy_event(line)

    assert event is not None
    assert event.operation == "query"
    assert event.duration_ms == 230
    assert event.namespace == "app.orders"


def test_parse_files_counts_parse_errors(tmp_path: Path) -> None:
    p = tmp_path / "sample.log"
    p.write_text(
        "\n".join(
            [
                '{"t":{"$date":"2026-02-24T00:00:01.000Z"},"s":"I","c":"COMMAND","msg":"Slow query","attr":{"type":"command","commandName":"find","ns":"db.col","command":{"find":"col","filter":{"x":1},"$db":"db"},"durationMillis":10}}',
                "2026-02-24T00:01:30.000+00:00 I COMMAND [conn42] query app.orders query: { find: \"orders\" } 230ms",
                "this is not a valid log line",
            ]
        ),
        encoding="utf-8",
    )

    events, total_lines, parse_errors = parse_files([p])

    assert total_lines == 3
    assert len(events) == 2
    assert parse_errors == 1


def test_parse_files_supports_gzip_by_extension(tmp_path: Path) -> None:
    p = tmp_path / "sample.log.gz"
    lines = [
        '{"t":{"$date":"2026-02-24T00:00:01.000Z"},"s":"I","c":"COMMAND","msg":"Slow query","attr":{"type":"command","commandName":"find","ns":"db.col","command":{"find":"col","filter":{"x":1},"$db":"db"},"durationMillis":10}}',
        "2026-02-24T00:01:30.000+00:00 I COMMAND [conn42] query app.orders query: { find: \"orders\" } 230ms",
    ]
    with gzip.open(p, "wt", encoding="utf-8") as f:
        f.write("\n".join(lines))

    events, total_lines, parse_errors = parse_files([p])

    assert total_lines == 2
    assert parse_errors == 0
    assert len(events) == 2
