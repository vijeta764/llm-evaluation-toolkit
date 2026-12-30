"""Command line interface for the LLM evaluation toolkit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .io import (
    load_cases,
    load_rubric,
    write_json_report,
    write_markdown_report,
)
from .scoring import evaluate_cases

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-eval",
        description="Score LLM responses against a rubric.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate = subparsers.add_parser(
        "evaluate",
        help="Evaluate cases from a JSONL file.",
    )
    evaluate.add_argument("--rubric", required=True, help="Rubric JSON file.")
    evaluate.add_argument("--cases", required=True, help="Cases JSONL file.")
    evaluate.add_argument("--out", help="Write a JSON report to this path.")
    evaluate.add_argument(
        "--markdown",
        help="Write a Markdown report to this path.",
    )
    return parser

def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "evaluate":
        rubric = load_rubric(args.rubric)
        cases = load_cases(args.cases)
        report = evaluate_cases(cases, rubric)

        if args.out:
            write_json_report(report, args.out)
        if args.markdown:
            write_markdown_report(report, args.markdown)

        print(
            f"Evaluated {report.total_cases} cases: "
            f"{report.passed_cases} passed, "
            f"average score {report.average_score:.3f}."
        )
        return 0

    return 2

if __name__ == "__main__":
    sys.exit(main())
