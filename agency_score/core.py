"""Core scoring functions for the Agency Score.

Every function returns a score from 0 to 100, or ``None`` when there is not
enough data to compute it. Each score operationalizes one research concept;
see README.md for the references behind each one.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean
from typing import Iterable, Optional, Sequence


def _ratio(numerator: float, denominator: float) -> Optional[float]:
    """Return numerator / denominator as a 0-100 score, or None if denominator is 0."""
    if denominator <= 0:
        return None
    return 100.0 * numerator / denominator


def think_first_rate(answered_before_ai: int, questions: int) -> Optional[float]:
    """Share of questions where the student answered before seeing the AI's answer.

    Concept: cognitive forcing (Buçinca, Malaya & Gajos, 2021).
    """
    return _ratio(answered_before_ai, questions)


def reliance_score(
    ai_errors_corrected: int,
    ai_errors_shown: int,
    ai_correct_accepted: int,
    ai_correct_shown: int,
) -> Optional[float]:
    """Average of correcting the AI when it is wrong and accepting it when it is right.

    Concept: appropriate reliance (Lee & See, 2004). This is a simplified,
    single-number version of the RSR and RAIR measures of Schemmer et al. (2023),
    which the original work reports as a pair.
    """
    parts = [
        _ratio(ai_errors_corrected, ai_errors_shown),
        _ratio(ai_correct_accepted, ai_correct_shown),
    ]
    parts = [p for p in parts if p is not None]
    return mean(parts) if parts else None


def help_seeking_score(hints_after_attempt: int, hints_total: int) -> Optional[float]:
    """Share of hint requests made after the student had already tried something.

    Concept: help-seeking as part of self-regulated learning
    (Aleven et al., 2003; Zimmerman, 2002).
    """
    return _ratio(hints_after_attempt, hints_total)


# Leppink et al. (2013) 10-item cognitive load scale, rated 0-10 per item.
# Default positions (1-based) of the extraneous-load items. Check them against
# the version of the questionnaire you use, and pass your own if they differ.
DEFAULT_EXTRANEOUS_ITEMS: Sequence[int] = (4, 5, 6)


def clarity_score(
    cl_responses: Sequence[float],
    extraneous_items: Sequence[int] = DEFAULT_EXTRANEOUS_ITEMS,
) -> Optional[float]:
    """100 minus 10 times the mean extraneous-load rating (0-10 scale).

    Higher means less effort wasted on the tool itself.
    Concept: extraneous cognitive load (Leppink et al., 2013; Sweller et al., 2019).
    """
    try:
        values = [float(cl_responses[i - 1]) for i in extraneous_items]
    except (IndexError, TypeError):
        return None
    if any(v < 0 or v > 10 for v in values):
        raise ValueError("Cognitive load items must be rated from 0 to 10.")
    return 100.0 - 10.0 * mean(values)


def retention_score(posttest_correct: int, posttest_items: int) -> Optional[float]:
    """Percent correct on the final test taken with the AI switched off.

    Concept: performance without AI after AI-assisted practice (Bastani et al., 2025).
    """
    return _ratio(posttest_correct, posttest_items)


@dataclass
class StudentCounts:
    """Everything needed to score one student. Leave a field at 0 if not collected."""

    student_id: str
    questions: int = 0
    answered_before_ai: int = 0
    ai_errors_shown: int = 0
    ai_errors_corrected: int = 0
    ai_correct_shown: int = 0
    ai_correct_accepted: int = 0
    hints_total: int = 0
    hints_after_attempt: int = 0
    cl_responses: list[float] = field(default_factory=list)
    pretest_correct: int = 0
    pretest_items: int = 0
    posttest_correct: int = 0
    posttest_items: int = 0


@dataclass
class AgencyReport:
    student_id: str
    think_first: Optional[float]
    reliance: Optional[float]
    help_seeking: Optional[float]
    clarity: Optional[float]
    retention: Optional[float]
    retention_change: Optional[float]
    agency_score: Optional[float]
    retention_red_flag: bool

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def score_student(c: StudentCounts) -> AgencyReport:
    """Compute the five scores and their average for one student.

    The Agency Score is the plain average of the scores that could be computed.
    It is a simple way to compare designs, not a validated index.
    A drop from pre-test to post-test sets ``retention_red_flag``.
    """
    think = think_first_rate(c.answered_before_ai, c.questions)
    rel = reliance_score(
        c.ai_errors_corrected, c.ai_errors_shown, c.ai_correct_accepted, c.ai_correct_shown
    )
    help_ = help_seeking_score(c.hints_after_attempt, c.hints_total)
    clar = clarity_score(c.cl_responses) if c.cl_responses else None
    ret = retention_score(c.posttest_correct, c.posttest_items)
    pre = _ratio(c.pretest_correct, c.pretest_items)
    change = ret - pre if (ret is not None and pre is not None) else None

    available = [s for s in (think, rel, help_, clar, ret) if s is not None]
    agency = mean(available) if available else None

    return AgencyReport(
        student_id=c.student_id,
        think_first=think,
        reliance=rel,
        help_seeking=help_,
        clarity=clar,
        retention=ret,
        retention_change=change,
        agency_score=agency,
        retention_red_flag=change is not None and change < 0,
    )


def score_group(students: Iterable[StudentCounts]) -> dict:
    """Average each score across a group of students (for comparing two designs)."""
    reports = [score_student(s) for s in students]
    keys = ["think_first", "reliance", "help_seeking", "clarity", "retention", "agency_score"]
    summary = {"n": len(reports)}
    for k in keys:
        vals = [getattr(r, k) for r in reports if getattr(r, k) is not None]
        summary[k] = mean(vals) if vals else None
    summary["students_with_retention_drop"] = sum(r.retention_red_flag for r in reports)
    return summary
