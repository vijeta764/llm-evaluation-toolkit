"""Deterministic checks.

Every check returns a score between 0.0 and 1.0 plus a short reason.
Reasons are part of the report, so a failing score is debuggable without
rerunning the evaluation.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

CheckResult = tuple[float, str]
CheckFunction = Callable[[str, dict[str, Any]], CheckResult]

def _terms(config: dict[str, Any]) -> list[str]:
    terms = config.get("terms")
    if not isinstance(terms, list) or not terms:
        raise ValueError("Check config must define a non-empty 'terms' list.")
    return [str(term) for term in terms]

def required_terms(response: str, config: dict[str, Any]) -> CheckResult:
    terms = _terms(config)
    lowered = response.lower()
    missing = [term for term in terms if term.lower() not in lowered]
    score = (len(terms) - len(missing)) / len(terms)
    if missing:
        return score, f"Missing required term(s): {', '.join(missing)}."
    return 1.0, "All required terms are present."

def forbidden_terms(response: str, config: dict[str, Any]) -> CheckResult:
    terms = _terms(config)
    lowered = response.lower()
    found = [term for term in terms if term.lower() in lowered]
    if found:
        return 0.0, f"Forbidden term(s) present: {', '.join(found)}."
    return 1.0, "No forbidden terms are present."

def max_words(response: str, config: dict[str, Any]) -> CheckResult:
    limit = int(config["limit"])
    if limit <= 0:
        raise ValueError("max_words limit must be positive.")
    count = len(response.split())
    if count <= limit:
        return 1.0, f"Response is {count} words, within the {limit}-word limit."
    return 0.0, f"Response is {count} words, over the {limit}-word limit."

def valid_json(response: str, config: dict[str, Any]) -> CheckResult:
    try:
        parsed = json.loads(response)
    except json.JSONDecodeError as error:
        return 0.0, f"Response is not valid JSON: {error.msg}."
    required_keys = config.get("required_keys", [])
    if required_keys:
        if not isinstance(parsed, dict):
            return 0.0, "Response is valid JSON but not an object."
        missing = [key for key in required_keys if key not in parsed]
        if missing:
            return 0.0, f"JSON is missing required key(s): {', '.join(missing)}."
    return 1.0, "Response is valid JSON."

CHECKS: dict[str, CheckFunction] = {
    "required_terms": required_terms,
    "forbidden_terms": forbidden_terms,
    "max_words": max_words,
    "valid_json": valid_json,
}

def run_check(response: str, config: dict[str, Any]) -> CheckResult:
    check_type = str(config.get("type", ""))
    try:
        check = CHECKS[check_type]
    except KeyError:
        supported = ", ".join(sorted(CHECKS))
        raise ValueError(
            f"Unknown check type {check_type!r}. Supported types: {supported}."
        ) from None
    return check(response, config)
