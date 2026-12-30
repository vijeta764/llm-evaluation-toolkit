"""Loading rubrics and cases, and writing evaluation reports."""

from __future__ import annotations

import json
from pathlib import Path

from .models import Criterion, EvaluationCase, Rubric
from .scoring import EvaluationReport

def load_rubric(path: str | Path) -> Rubric:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    criteria = tuple(
        Criterion(
            id=str(item["id"]),
            description=str(item.get("description", "")),
            weight=float(item.get("weight", 1)),
            check=dict(item.get("check") or {}),
        )
        for item in data.get("criteria", [])
    )
    return Rubric(
        name=str(data.get("name", "rubric")),
        pass_threshold=float(
            data.get("pass_threshold", data.get("threshold", 0.8))
        ),
        criteria=criteria,
    )

def load_cases(path: str | Path) -> list[EvaluationCase]:
    cases = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        cases.append(
            EvaluationCase(
                id=str(item.get("id") or item.get("case_id") or len(cases) + 1),
                prompt=str(item.get("prompt", "")),
                response=str(item.get("response") or item.get("output") or ""),
            )
        )
    return cases

def report_to_dict(report: EvaluationReport) -> dict:
    return {
        "total_cases": report.total_cases,
        "passed_cases": report.passed_cases,
        "pass_rate": report.pass_rate,
        "average_score": report.average_score,
        "results": [
            {
                "case_id": result.case_id,
                "score": result.score,
                "passed": result.passed,
                "criteria": [
                    {
                        "criterion_id": item.criterion_id,
                        "passed": item.passed,
                        "weight": item.weight,
                        "explanation": item.explanation,
                    }
                    for item in result.criterion_results
                ],
            }
            for result in report.results
        ],
    }

def write_json_report(report: EvaluationReport, path: str | Path) -> None:
    Path(path).write_text(
        json.dumps(report_to_dict(report), indent=2) + "\n",
        encoding="utf-8",
    )

def render_markdown(report: EvaluationReport) -> str:
    lines = [
        "# Evaluation Report",
        "",
        f"- Total cases: {report.total_cases}",
        f"- Passed cases: {report.passed_cases}",
        f"- Pass rate: {report.pass_rate:.0%}",
        f"- Average score: {report.average_score:.3f}",
        "",
        "| Case | Score | Passed |",
        "| --- | ---: | --- |",
    ]
    for result in report.results:
        passed = "yes" if result.passed else "no"
        lines.append(f"| {result.case_id} | {result.score:.3f} | {passed} |")
    lines.append("")
    return "\n".join(lines)

def write_markdown_report(report: EvaluationReport, path: str | Path) -> None:
    Path(path).write_text(render_markdown(report), encoding="utf-8")
