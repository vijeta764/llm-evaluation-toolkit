import json
from pathlib import Path

from llm_evaluation_toolkit.cli import main

ROOT = Path(__file__).resolve().parents[1]

def test_cli_runs_the_bundled_example(tmp_path: Path, capsys) -> None:
    out = tmp_path / "report.json"
    markdown = tmp_path / "report.md"
    exit_code = main(
        [
            "evaluate",
            "--rubric",
            str(ROOT / "examples" / "rubric.json"),
            "--cases",
            str(ROOT / "examples" / "cases.jsonl"),
            "--out",
            str(out),
            "--markdown",
            str(markdown),
        ]
    )
    assert exit_code == 0
    assert "Average score: 0.80" in capsys.readouterr().out
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["total_cases"] == 3
    assert report["passed_cases"] == 2
    assert "refund-complete" in markdown.read_text(encoding="utf-8")

def test_cli_fail_under_returns_one() -> None:
    exit_code = main(
        [
            "evaluate",
            "--rubric",
            str(ROOT / "examples" / "rubric.json"),
            "--cases",
            str(ROOT / "examples" / "cases.jsonl"),
            "--fail-under",
            "0.95",
        ]
    )
    assert exit_code == 1

def test_cli_invalid_input_returns_two(tmp_path: Path) -> None:
    bad_cases = tmp_path / "cases.jsonl"
    bad_cases.write_text("not json\n", encoding="utf-8")
    exit_code = main(
        [
            "evaluate",
            "--rubric",
            str(ROOT / "examples" / "rubric.json"),
            "--cases",
            str(bad_cases),
        ]
    )
    assert exit_code == 2
