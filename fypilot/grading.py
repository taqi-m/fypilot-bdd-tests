"""Supervisor rubric grading — supervisor.js recompute()."""
from __future__ import annotations

#: Rubric criteria and their maximum marks (sum = 100), as on supervisor.html
RUBRIC = {
    "Problem Definition": 20,
    "Literature Review": 20,
    "Methodology & Design": 20,
    "Feasibility": 20,
    "Presentation & Clarity": 20,
}


def rubric_total(scores: dict) -> int:
    """Validate each criterion against its maximum and return the total out of 100."""
    missing = set(RUBRIC) - set(scores)
    if missing:
        raise KeyError(f"Missing criteria: {sorted(missing)}")
    total = 0
    for criterion, value in scores.items():
        if criterion not in RUBRIC:
            raise KeyError(f"Unknown criterion: {criterion}")
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"{criterion} score must be an integer")
        if not 0 <= value <= RUBRIC[criterion]:
            raise ValueError(f"{criterion} must be between 0 and {RUBRIC[criterion]}")
        total += value
    return total


def letter_grade(total: int) -> str:
    """A+ >= 85, A >= 75, B >= 65, C >= 50, otherwise F."""
    if not 0 <= total <= 100:
        raise ValueError("total must be 0-100")
    if total >= 85:
        return "A+"
    if total >= 75:
        return "A"
    if total >= 65:
        return "B"
    if total >= 50:
        return "C"
    return "F"
