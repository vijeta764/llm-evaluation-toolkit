"""Deterministic, rubric-based scoring of LLM responses."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .models import Criterion, EvaluationCase, Rubric

@dataclass(frozen=True)
class CriterionResult:
    criterion_id: str
    passed: bool
    weight: float
    explanation: str

@dataclass(frozen=True)
class CaseResult:
    case_id: str
    score: float
    passed: bool
    criterion_results: tuple[CriterionResult, ...]

@dataclass(frozen=True)
class EvaluationReport:
    total_cases: int
    passed_cases: int
    average_score: float
    results: tuple[CaseResult, ...]

    @property
    def pass_rate(self) -> float:
        if self.total_cases == 0:
            return 0.0
        return self.passed_cases / self.total_cases

def _terms(check: dict) -> list[str]:
    terms = check.get("terms") or check.get("values") or []
    if isinstance(terms, str):
        return [terms]
    return [str(term) for term in terms]

def _run_check(criterion: Criterion, response: str) -> tuple[bool, str]:
    check = criterion.check or {}
    check_type = str(check.get("type", "")).lower()
    text = response.lower()

    if check_type in {"required_terms", "contains_all"}:
        missing = [t for t in _terms(check) if t.lower() not in text]
        if missing:
            return False, f"Missing required terms: {', '.join(missing)}"
        return True, "All required terms are present."

    if check_type in {"forbidden_terms", "contains_none"}:
        found = [t for t in _terms(check) if t.lower() in text]
        if found:
            return False, f"Forbidden terms found: {', '.join(found)}"
        return True, "No forbidden terms found."

    if check_type in {"contains", "required_term"}:
        term = str(check.get("term") or check.get("value") or "")
        passed = term.lower() in text
        return passed, f"Required term {'found' if passed else 'missing'}: {term}"

    if check_type in {"not_contains", "forbidden_term"}:
        term = str(check.get("term") or check.get("value") or "")
        passed = term.lower() not in text
        return passed, f"Forbidden term {'absent' if passed else 'found'}: {term}"

    if check_type == "min_length":
        minimum = int(check.get("value") or check.get("min_length") or 0)
        passed = len(response) >= minimum
        return passed, f"Length {len(response)}, minimum {minimum}."

    if check_type == "max_length":
        maximum = int(check.get("value") or check.get("max_length") or 0)
        passed = len(response) <= maximum
        return passed, f"Length {len(response)}, maximum {maximum}."

    if check_type in {"regex", "pattern"}:
        pattern = str(check.get("pattern") or check.get("value") or "")
        passed = re.search(pattern, response) is not None
        return passed, f"Pattern {'matched' if passed else 'did not match'}."

    if check_type == "equals":
        expected = str(check.get("value") or "")
        passed = response.strip() == expected.strip()
        return passed, "Exact match." if passed else "Not an exact match."

    return False, f"Unsupported check type: {check_type or 'missing'}"

def evaluate_case(case: EvaluationCase, rubric: Rubric) -> CaseResult:
    results = []
    for criterion in rubric.criteria:
        passed, explanation = _run_check(criterion, case.response)
        results.append(
            CriterionResult(
                criterion_id=criterion.id,
                passed=passed,
                weight=criterion.weight,
                explanation=explanation,
            )
        )
    total_weight = sum(result.weight for result in results)
    earned = sum(result.weight for result in results if result.passed)
    score = earned / total_weight if total_weight else 0.0
    return CaseResult(
        case_id=case.id,
        score=score,
        passed=score >= rubric.pass_threshold,
        criterion_results=tuple(results),
    )

def evaluate_cases(
    cases: list[EvaluationCase] | tuple[EvaluationCase, ...],
    rubric: Rubric,
) -> EvaluationReport:
    results = tuple(evaluate_case(case, rubric) for case in cases)
    passed = sum(1 for result in results if result.passed)
    average = (
        sum(result.score for result in results) / len(results) if results else 0.0
    )
    return EvaluationReport(
        total_cases=len(results),
        passed_cases=passed,
        average_score=average,
        results=results,
    )
