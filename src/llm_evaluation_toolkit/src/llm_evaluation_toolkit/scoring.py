"""Weighted scoring of evaluation cases against a rubric."""

from __future__ import annotations

from collections.abc import Iterable

from .checks import run_check
from .models import CaseResult, CriterionScore, EvaluationCase, EvaluationReport, Rubric

def evaluate_case(case: EvaluationCase, rubric: Rubric) -> CaseResult:
    criterion_scores = []
    for criterion in rubric.criteria:
        score, reason = run_check(case.response, criterion.check)
        criterion_scores.append(
            CriterionScore(
                criterion_id=criterion.id,
                score=round(score, 4),
                weight=criterion.weight,
                reason=reason,
            )
        )

    total_weight = sum(criterion.weight for criterion in rubric.criteria)
    weighted_score = (
        sum(item.score * item.weight for item in criterion_scores) / total_weight
    )
    rounded = round(weighted_score, 4)
    return CaseResult(
        case_id=case.id,
        score=rounded,
        passed=rounded >= rubric.pass_threshold,
        criteria=tuple(criterion_scores),
    )

def evaluate_cases(
    cases: Iterable[EvaluationCase], rubric: Rubric
) -> EvaluationReport:
    results = tuple(evaluate_case(case, rubric) for case in cases)
    if not results:
        raise ValueError("At least one evaluation case is required.")
    average = round(sum(result.score for result in results) / len(results), 4)
    return EvaluationReport(
        rubric_name=rubric.name,
        pass_threshold=rubric.pass_threshold,
        average_score=average,
        passed_cases=sum(1 for result in results if result.passed),
        total_cases=len(results),
        results=results,
    )
