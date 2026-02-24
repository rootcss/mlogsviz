from pathlib import Path
from types import SimpleNamespace

from mlogviz.analytics import summarize
from mlogviz.parser import parse_files
from mlogviz.report import render_html


def _args() -> SimpleNamespace:
    return SimpleNamespace(sort="sum", rounding=1, tsort="duration", debug=False, verbose=False)


def test_report_contains_click_header_sort_and_no_sort_dropdown(tmp_path: Path) -> None:
    p = tmp_path / "sample.log"
    p.write_text(
        '{"t":{"$date":"2026-02-24T00:00:10.000Z"},"s":"I","c":"COMMAND","msg":"Slow query","attr":{"type":"command","commandName":"find","ns":"tenantZ.events","command":{"find":"events","filter":{"kind":"x"},"$db":"tenantZ"},"durationMillis":120}}\n',
        encoding="utf-8",
    )

    events, total_lines, parse_errors = parse_files([p])
    data = summarize(events, total_lines, parse_errors, _args())
    html = render_html(data, [Path("synthetic.log")])

    assert "th class='sortable'" in html
    assert "Sort by <select" not in html
    assert "subtab-btn:disabled" in html
    assert "Filter rows" in html
    assert 'data-tab="experimental"' in html
    assert "experimentalSubtabs" in html
    assert "exp-query-risk-chart" in html
    assert "exp-minute-regressions-chart" in html
    assert "exp-tenant-hotspots-chart" in html
    assert 'id="plotSelection"' in html
    assert 'scatterCanvas.addEventListener("click"' in html


def test_report_escapes_payload_and_source_paths(tmp_path: Path) -> None:
    p = tmp_path / "xss.log"
    p.write_text(
        '{"t":{"$date":"2026-02-24T00:00:10.000Z"},"s":"I","c":"COMMAND","msg":"</script><script>window.__XSS__=1</script>","attr":{"type":"command","commandName":"find","ns":"tenantZ.events","command":{"find":"events","filter":{"kind":"x"},"$db":"tenantZ"},"durationMillis":120}}\n',
        encoding="utf-8",
    )

    events, total_lines, parse_errors = parse_files([p])
    data = summarize(events, total_lines, parse_errors, _args())
    html = render_html(data, [Path("/tmp/<img onerror=1>.log")])

    assert "</script><script>window.__XSS__=1</script>" not in html
    assert "\\u003c/script\\u003e\\u003cscript\\u003ewindow.__XSS__=1\\u003c/script\\u003e" in html
    assert "/tmp/&lt;img onerror=1&gt;.log" in html
    assert "/tmp/<img onerror=1>.log" not in html
