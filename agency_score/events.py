"""Turn a simple event log (CSV) into per-student counts.

Log one row per event with three columns: ``student_id,event,value``.

Supported events (``value`` is empty unless stated):

==========================  ==================================================
event                       meaning
==========================  ==================================================
question                    a question or task was shown
answered_before_ai          the student answered before seeing the AI's answer
ai_error_shown              the AI showed an answer with a known error
ai_error_corrected          the student corrected that wrong answer
ai_correct_shown            the AI showed a correct answer
ai_correct_accepted         the student accepted that correct answer
hint                        the student asked for a hint
hint_after_attempt          the hint came after the student had tried something
cognitive_load              value = 10 ratings 0-10 separated by ``;``
pretest                     value = ``correct/items``, AI switched off
posttest                    value = ``correct/items``, AI switched off
==========================  ==================================================
"""

from __future__ import annotations

import csv
from collections import OrderedDict
from typing import Iterable, TextIO

from .core import StudentCounts

_COUNTERS = {
    "question": "questions",
    "answered_before_ai": "answered_before_ai",
    "ai_error_shown": "ai_errors_shown",
    "ai_error_corrected": "ai_errors_corrected",
    "ai_correct_shown": "ai_correct_shown",
    "ai_correct_accepted": "ai_correct_accepted",
    "hint": "hints_total",
    "hint_after_attempt": "hints_after_attempt",
}


def _fraction(value: str) -> tuple[int, int]:
    correct, items = value.split("/")
    return int(correct), int(items)


def counts_from_rows(rows: Iterable[dict]) -> list[StudentCounts]:
    students: "OrderedDict[str, StudentCounts]" = OrderedDict()
    for row in rows:
        sid = (row.get("student_id") or "").strip()
        event = (row.get("event") or "").strip()
        value = (row.get("value") or "").strip()
        if not sid or not event:
            continue
        s = students.setdefault(sid, StudentCounts(student_id=sid))
        if event in _COUNTERS:
            attr = _COUNTERS[event]
            setattr(s, attr, getattr(s, attr) + 1)
        elif event == "cognitive_load":
            s.cl_responses = [float(v) for v in value.split(";") if v.strip()]
        elif event == "pretest":
            s.pretest_correct, s.pretest_items = _fraction(value)
        elif event == "posttest":
            s.posttest_correct, s.posttest_items = _fraction(value)
        else:
            raise ValueError(f"Unknown event '{event}' for student '{sid}'.")
    return list(students.values())


def counts_from_csv(f: TextIO) -> list[StudentCounts]:
    return counts_from_rows(csv.DictReader(f))
