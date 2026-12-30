"""Loading rubrics and cases, and writing reports."""

from __future__ import annotations

import json
from pathlib import Path

from .models import EvaluationCase, EvaluationReport, Rubric

def load_rubric(path: str | Path) -> Rubric:
    with Path(path).open(encoding="utf-8") as file:
        return Rubric.from_dict(json.load(file))

def load_cases(path: str | Path) -> list[EvaluationCase]:
    cases = []
    with Path(path).open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                cases.append(EvaluationCase.from_dict(json.loads(line)))
            except (json.JSONDecodeError, KeyError) as error:
                raise ValueError(
                    f"Invalid evaluation case on line {line_number}: {error}"
                ) from error
    if not cases:
        raise ValueError("The cases file contains no evaluation cases.")
    return cases

def write_json_report(report: EvaluationReport, path: str | Path) -> None:
    Path(path).write_text(
        json.dumps(report.to_dict(), indent=2) + "\n", encoding="utf-8"
    )

def render_markdown_report(report: EvaluationReport) -> str:
    lines = [
        f"# Evaluation Report: {report.rubric_name}",
        "",
        f"Average score: **{report.average_score:.2f}** "
        f"({report.passed_cases}/{report.total_cases} cases passed, "
        f"threshold {report.pass_threshold:.2f})",
        "",
        "| Case | Score | Result |",
        "| --- | ---: | --- |",
    ]
    for result in report.results:
        status = "Pass" if result.passed else "Fail"
        lines.append(f"| {result.case_id} | {result.score:.2f} | {status} |")

    lines.extend(["", "## Criterion Details", ""])
    for result in report.results:
        lines.append(f"### {result.case_id}")
        lines.append("")
        for criterion in result.criteria:
            lines.append(
                f"- `{criterion.criterion_id}`: {criterion.score:.2f} "
                f"(weight {criterion.weight:g}). {criterion.reason}"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"

def write_markdown_report(report: EvaluationReport, path: str | Path) -> None:
    Path(path).write_text(render_markdown_report(report), encoding="utf-8")
