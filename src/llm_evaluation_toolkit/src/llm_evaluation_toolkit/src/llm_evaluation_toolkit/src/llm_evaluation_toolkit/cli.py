"""Command-line interface.

Exit codes:
    0  Evaluation ran and met the requested threshold.
    1  Evaluation ran but scored below the requested threshold.
    2  Invalid input, such as a malformed rubric or cases file.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .io import load_cases, load_rubric, write_json_report, write_markdown_report
from .scoring import evaluate_cases

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="llm-eval")
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate = subparsers.add_parser(
        "evaluate", help="Score responses in a JSONL file against a rubric."
    )
    evaluate.add_argument("--rubric", required=True, help="Path to rubric JSON.")
    evaluate.add_argument("--cases", required=True, help="Path to cases JSONL.")
    evaluate.add_argument("--out", help="Write the JSON report to this path.")
    evaluate.add_argument("--markdown", help="Write a Markdown report to this path.")
    evaluate.add_argument(
        "--fail-under",
        type=float,
        help="Exit with code 1 if the average score is below this value.",
    )
    return parser

def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rubric = load_rubric(args.rubric)
        cases = load_cases(args.cases)
        report = evaluate_cases(cases, rubric)
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    if args.out:
        write_json_report(report, args.out)
    if args.markdown:
        write_markdown_report(report, args.markdown)

    print(
        f"Evaluated {report.total_cases} cases. "
        f"Average score: {report.average_score:.2f}. "
        f"Passed: {report.passed_cases}/{report.total_cases}."
    )
    if args.fail_under is not None and report.average_score < args.fail_under:
        print(
            f"Average score {report.average_score:.2f} is below "
            f"the required {args.fail_under:.2f}.",
            file=sys.stderr,
        )
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
