from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import CoverageError, analyze_document, load_document, render_markdown_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="citation-heatmap",
        description="Score paragraph-level citation coverage for a draft document.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze = subparsers.add_parser("analyze", help="Analyze a draft JSON file.")
    analyze.add_argument("input", help="Path to the input draft JSON file.")
    analyze.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Output format for the report.",
    )
    analyze.add_argument("--output", help="Optional output file path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        document = load_document(Path(args.input))
        report = analyze_document(document)
    except CoverageError as exc:
        payload = {"error": str(exc), "code": "invalid_input"}
        sys.stderr.write(json.dumps(payload, indent=2) + "\n")
        return 2

    if args.format == "markdown":
        output = render_markdown_report(report)
    else:
        output = json.dumps(report, indent=2) + "\n"

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
