from pathlib import Path
from types import SimpleNamespace

from mlogviz.analytics import summarize
from mlogviz.parser import parse_files
from mlogviz.report import render_html


FIXTURE = Path(__file__).resolve().parent / "fixtures" / "synthetic_unique.log"


def _args() -> SimpleNamespace:
    return SimpleNamespace(sort='sum', rounding=1, tsort='duration', debug=False, verbose=False)


def test_synthetic_fixture_end_to_end_sections_present() -> None:
    events, total_lines, parse_errors = parse_files([FIXTURE])
    data = summarize(events, total_lines, parse_errors, _args())

    # integration sanity: can parse large mixed fixture and render report
    assert total_lines >= 50
    assert data['meta']['parsedEvents'] >= 50
    assert 'logInfo' in data
    assert 'queries' in data['logInfo']
    assert 'connections' in data['logInfo']

    html = render_html(data, [FIXTURE])
    assert 'mlogviz' in html
    assert 'mongodb server log insights' in html
