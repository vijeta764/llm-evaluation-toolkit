"""Deterministic rubric-based scoring for LLM responses."""

from .models import Criterion, EvaluationCase, EvaluationReport, Rubric
from .scoring import evaluate_case, evaluate_cases

__all__ = [
    "Criterion",
    "EvaluationCase",
    "EvaluationReport",
    "Rubric",
    "evaluate_case",
    "evaluate_cases",
]

__version__ = "0.1.0"
