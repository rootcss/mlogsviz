from pathlib import Path
from types import SimpleNamespace

from mlogviz.analytics import summarize
from mlogviz.parser import parse_files


def _args() -> SimpleNamespace:
    return SimpleNamespace(
        sort="sum",
        rounding=1,
        tsort="duration",
        debug=False,
        verbose=False,
    )


def test_summarize_returns_expected_sections(tmp_path: Path) -> None:
    p = tmp_path / "synthetic.log"
    p.write_text(
        "\n".join(
            [
                '{"t":{"$date":"2026-02-24T00:00:01.000Z"},"s":"I","c":"NETWORK","msg":"connection accepted","attr":{"connectionId":1,"remote":"10.0.0.1:50123","clientMetadata":{"driver":{"name":"synthetic-driver","version":"1.0.0"},"application":{"name":"app-a"},"os":{"type":"linux"}}}}',
                '{"t":{"$date":"2026-02-24T00:00:05.000Z"},"s":"I","c":"NETWORK","msg":"connection ended","attr":{"connectionId":1,"remote":"10.0.0.1:50123"}}',
                '{"t":{"$date":"2026-02-24T00:00:10.000Z"},"s":"I","c":"COMMAND","msg":"Slow query","attr":{"type":"command","commandName":"find","ns":"tenantB.orders","command":{"find":"orders","filter":{"userId":"507f1f77bcf86cd799439011"},"$db":"tenantB"},"durationMillis":250}}',
                '{"t":{"$date":"2026-02-24T00:00:20.000Z"},"s":"I","c":"TXN","msg":"transaction","attr":{"timeActiveMicros":1000,"timeInactiveMicros":2000,"durationMillis":7}}',
            ]
        ),
        encoding="utf-8",
    )

    events, total_lines, parse_errors = parse_files([p])
    out = summarize(events, total_lines, parse_errors, _args())

    assert out["meta"]["totalLines"] == 4
    assert out["logInfo"]["clients"]
    assert out["logInfo"]["connections"]["summary"]["total opened"] == 1
    assert out["logInfo"]["queries"]
    assert out["logInfo"]["transactions"]
    assert "experimental" in out
    assert out["experimental"]["queryRisk"]["rows"]
    assert out["experimental"]["minuteRegressions"]["rows"]
    assert out["experimental"]["tenantHotspots"]["rows"]

    query_row = out["logInfo"]["queries"][0]
    expected_cols = {
        "namespace",
        "operation",
        "pattern",
        "count",
        "min (ms)",
        "max (ms)",
        "95%-ile (ms)",
        "sum (ms)",
        "mean (ms)",
        "allowDiskUse",
    }
    assert expected_cols.issubset(query_row.keys())
