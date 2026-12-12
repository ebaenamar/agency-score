"""Agency Score: measure whether an AI learning tool builds student agency."""

from .core import (
    AgencyReport,
    StudentCounts,
    clarity_score,
    help_seeking_score,
    reliance_score,
    retention_score,
    score_group,
    score_student,
    think_first_rate,
)
from .events import counts_from_csv, counts_from_rows

__all__ = [
    "AgencyReport",
    "StudentCounts",
    "clarity_score",
    "counts_from_csv",
    "counts_from_rows",
    "help_seeking_score",
    "reliance_score",
    "retention_score",
    "score_group",
    "score_student",
    "think_first_rate",
]
__version__ = "0.1.0"
