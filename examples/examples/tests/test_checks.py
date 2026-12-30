import pytest

from llm_evaluation_toolkit.checks import run_check

def test_required_terms_scores_partial_matches() -> None:
    score, reason = run_check(
        "Returns are open for 30 days.",
        {"type": "required_terms", "terms": ["30 days", "order number"]},
    )
    assert score == 0.5
    assert "order number" in reason

def test_forbidden_terms_fail_the_criterion() -> None:
    score, _ = run_check(
        "This outcome is guaranteed.",
        {"type": "forbidden_terms", "terms": ["guaranteed"]},
    )
    assert score == 0.0

def test_max_words() -> None:
    assert run_check("one two three", {"type": "max_words", "limit": 3})[0] == 1.0
    assert run_check("one two three four", {"type": "max_words", "limit": 3})[0] == 0.0

def test_valid_json_with_required_keys() -> None:
    config = {"type": "valid_json", "required_keys": ["status", "score"]}
    assert run_check('{"status": "ok", "score": 1}', config)[0] == 1.0
    assert run_check('{"status": "ok"}', config)[0] == 0.0
    assert run_check("not json", config)[0] == 0.0

def test_unknown_check_type_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown check type"):
        run_check("anything", {"type": "vibes"})
