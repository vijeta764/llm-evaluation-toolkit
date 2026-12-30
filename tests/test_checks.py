from llm_evaluation_toolkit.models import Criterion, EvaluationCase, Rubric
from llm_evaluation_toolkit.scoring import evaluate_case

def score_for(check: dict, response: str) -> float:
    rubric = Rubric(
        name="test",
        pass_threshold=0.5,
        criteria=(
            Criterion(
                id="only",
                description="Only criterion",
                weight=1,
                check=check,
            ),
        ),
    )
    case = EvaluationCase(id="case-1", prompt="", response=response)
    return evaluate_case(case, rubric).score

def test_required_terms() -> None:
    check = {"type": "required_terms", "terms": ["30 days", "refund"]}
    assert score_for(check, "Refund within 30 days.") == 1.0
    assert score_for(check, "Refund is possible.") == 0.0

def test_forbidden_terms() -> None:
    check = {"type": "forbidden_terms", "terms": ["guaranteed"]}
    assert score_for(check, "A refund may be issued.") == 1.0
    assert score_for(check, "A refund is guaranteed.") == 0.0

def test_min_length() -> None:
    check = {"type": "min_length", "value": 10}
    assert score_for(check, "1234567890") == 1.0
    assert score_for(check, "short") == 0.0

def test_regex() -> None:
    check = {"type": "regex", "pattern": r"\d+ days"}
    assert score_for(check, "Returns within 30 days.") == 1.0
    assert score_for(check, "Returns are accepted.") == 0.0
