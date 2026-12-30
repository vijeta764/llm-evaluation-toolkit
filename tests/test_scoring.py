import pytest

from llm_evaluation_toolkit.models import Criterion, EvaluationCase, Rubric
from llm_evaluation_toolkit.scoring import evaluate_case, evaluate_cases

def make_rubric() -> Rubric:
    return Rubric(
        name="test-rubric",
        pass_threshold=0.8,
        criteria=(
            Criterion(
                id="window",
                description="States the window",
                weight=3,
                check={"type": "required_terms", "terms": ["30 days"]},
            ),
            Criterion(
                id="promise",
                description="No absolute promise",
                weight=1,
                check={"type": "forbidden_terms", "terms": ["guaranteed"]},
            ),
        ),
    )

def test_weighted_score_and_pass_threshold() -> None:
    case = EvaluationCase(
        id="case-1",
        prompt="Can I return this?",
        response="Returns are open for 30 days, and the refund is guaranteed.",
    )
    result = evaluate_case(case, make_rubric())
    assert result.score == 0.75
    assert result.passed is False

def test_report_aggregates_cases() -> None:
    cases = [
        EvaluationCase(id="a", prompt="", response="30 days"),
        EvaluationCase(id="b", prompt="", response="No information given"),
    ]
    report = evaluate_cases(cases, make_rubric())
    assert report.total_cases == 2
    assert report.passed_cases == 1
    assert report.average_score == 0.625

def test_rubric_rejects_duplicate_criterion_ids() -> None:
    criterion = Criterion(
        id="same",
        description="",
        weight=1,
        check={"type": "required_terms", "terms": ["x"]},
    )
    with pytest.raises(ValueError, match="unique"):
        Rubric(name="bad", pass_threshold=0.5, criteria=(criterion, criterion))
