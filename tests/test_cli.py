import json
from pathlib import Path

from llm_evaluation_toolkit.cli import main

def test_evaluate_command_writes_reports(tmp_path: Path) -> None:
    rubric = {
        "name": "test-rubric",
        "pass_threshold": 0.5,
        "criteria": [
            {
                "id": "window",
                "description": "States the window",
                "weight": 1,
                "check": {"type": "required_terms", "terms": ["30 days"]},
            }
        ],
    }
    rubric_path = tmp_path / "rubric.json"
    cases_path = tmp_path / "cases.jsonl"
    out_path = tmp_path / "report.json"
    markdown_path = tmp_path / "report.md"

    rubric_path.write_text(json.dumps(rubric), encoding="utf-8")
    cases_path.write_text(
        json.dumps(
            {
                "id": "case-1",
                "prompt": "Can I return this?",
                "response": "Returns are open for 30 days.",
            }
        )
        + "\n",
        encoding="utf-8",
    )

    exit_code = main(
        [
            "evaluate",
            "--rubric",
            str(rubric_path),
            "--cases",
            str(cases_path),
            "--out",
            str(out_path),
            "--markdown",
            str(markdown_path),
        ]
    )

    assert exit_code == 0
    report = json.loads(out_path.read_text(encoding="utf-8"))
    assert report["total_cases"] == 1
    assert report["passed_cases"] == 1
    assert "Evaluation Report" in markdown_path.read_text(encoding="utf-8")
