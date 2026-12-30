"""Data models for rubrics, evaluation cases, and reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass(frozen=True)
class Criterion:
    """One weighted, checkable requirement in a rubric."""

    id: str
    description: str
    weight: float
    check: dict[str, Any]

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("Criterion id must not be empty.")
        if self.weight <= 0:
            raise ValueError(f"Criterion {self.id!r} weight must be positive.")
        if "type" not in self.check:
            raise ValueError(f"Criterion {self.id!r} check must define a type.")

@dataclass(frozen=True)
class Rubric:
    """A named set of criteria with a pass threshold."""

    name: str
    criteria: tuple[Criterion, ...]
    pass_threshold: float = 0.8

    def __post_init__(self) -> None:
        if not self.criteria:
            raise ValueError("A rubric needs at least one criterion.")
        if not 0.0 <= self.pass_threshold <= 1.0:
            raise ValueError("pass_threshold must be between 0.0 and 1.0.")
        ids = [criterion.id for criterion in self.criteria]
        if len(ids) != len(set(ids)):
            raise ValueError("Criterion ids must be unique within a rubric.")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Rubric:
        return cls(
            name=str(data["name"]),
            pass_threshold=float(data.get("pass_threshold", 0.8)),
            criteria=tuple(
                Criterion(
                    id=str(item["id"]),
                    description=str(item.get("description", "")),
                    weight=float(item.get("weight", 1.0)),
                    check=dict(item["check"]),
                )
                for item in data["criteria"]
            ),
        )

@dataclass(frozen=True)
class EvaluationCase:
    """One prompt and the response being scored."""

    id: str
    prompt: str
    response: str

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("Case id must not be empty.")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EvaluationCase:
        return cls(
            id=str(data["id"]),
            prompt=str(data.get("prompt", "")),
            response=str(data["response"]),
        )

@dataclass(frozen=True)
class CriterionScore:
    criterion_id: str
    score: float
    weight: float
    reason: str

@dataclass(frozen=True)
class CaseResult:
    case_id: str
    score: float
    passed: bool
    criteria: tuple[CriterionScore, ...]

@dataclass(frozen=True)
class EvaluationReport:
    rubric_name: str
    pass_threshold: float
    average_score: float
    passed_cases: int
    total_cases: int
    results: tuple[CaseResult, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
