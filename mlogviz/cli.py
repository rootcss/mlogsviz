import argparse
import webbrowser
from pathlib import Path

from .analytics import summarize
from .constants import VERSION
from .parser import parse_files
from .report import render_html


def add_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--no-progressbar", action="store_true", help="disable progress output")
    parser.add_argument("--debug", action="store_true", help="show debug output")
    parser.add_argument("--verbose", action="store_true", help="show verbose output")

    parser.add_argument("--clients", action="store_true", help="show client metadata section")
    parser.add_argument("--connections", action="store_true", help="show opened/closed connection section")
    parser.add_argument("--connstats", action="store_true", help="show connection duration stats section")
    parser.add_argument("--cursors", action="store_true", help="show cursor section")
    parser.add_argument("--distinct", action="store_true", help="show distinct message section")
    parser.add_argument("--queries", action="store_true", help="show query pattern section")
    parser.add_argument(
        "--sort",
        action="store",
        default="sum",
        choices=["namespace", "pattern", "count", "min", "max", "mean", "95%", "sum"],
    )
    parser.add_argument(
        "--rounding",
        action="store",
        type=int,
        default=1,
        choices=range(0, 5),
        help="Number of decimal places for rounding calculated stats",
    )
    parser.add_argument("--restarts", action="store_true", help="show restart section")
    parser.add_argument("--rsinfo", action="store_true", help="show replica set info section")
    parser.add_argument("--rsstate", action="store_true", help="show replica set state section")
    parser.add_argument("--sharding", action="store_true", help="show sharding section")
    parser.add_argument("--errors", action="store_true", help="show sharding errors section")
    parser.add_argument("--migrations", action="store_true", help="show migrations section")
    parser.add_argument("--storagestats", action="store_true", help="show storage stats section")
    parser.add_argument("--transactions", action="store_true", help="show transaction section")
    parser.add_argument("--tsort", action="store", default="duration", choices=["duration"])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Parse MongoDB logs and generate a tabbed browser report.")
    parser.add_argument("logfile", nargs="+", type=Path, help="logfile(s) to parse")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    add_flags(parser)
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("mongo-log-report.html"),
        help="HTML report output path (default: ./mongo-log-report.html)",
    )
    parser.add_argument(
        "--open",
        dest="open_browser",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Open report in browser after generation (default: true)",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    missing = [p for p in args.logfile if not p.exists()]
    if missing:
        raise SystemExit("log file(s) not found:\n" + "\n".join(str(p) for p in missing))

    events, total_lines, parse_errors = parse_files(args.logfile)
    data = summarize(events, total_lines, parse_errors, args)
    html = render_html(data, args.logfile)
    args.output.write_text(html, encoding="utf-8")

    absolute = args.output.resolve()
    print(f"report generated: {absolute}")
    if args.open_browser:
        webbrowser.open(absolute.as_uri())
        print("opened in default browser")
    return 0
