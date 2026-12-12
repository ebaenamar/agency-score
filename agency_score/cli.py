"""Command line: ``agency-score events.csv`` prints one row per student plus a group average."""

from __future__ import annotations

import argparse
import json
import sys

from .core import score_group, score_student
from .events import counts_from_csv


def _fmt(v):
    return "  -  " if v is None else f"{v:5.1f}"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Compute Agency Scores from an event log CSV.")
    p.add_argument("csv", help="CSV with columns student_id,event,value")
    p.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = p.parse_args(argv)

    with open(args.csv, newline="", encoding="utf-8") as f:
        students = counts_from_csv(f)
    reports = [score_student(s) for s in students]
    group = score_group(students)

    if args.json:
        json.dump({"students": [r.as_dict() for r in reports], "group": group}, sys.stdout, indent=2)
        print()
        return 0

    print(f"{'student':<12} think  relia  help   clar   reten  AGENCY  flag")
    for r in reports:
        flag = "retention drop" if r.retention_red_flag else ""
        print(
            f"{r.student_id:<12} {_fmt(r.think_first)}  {_fmt(r.reliance)}  {_fmt(r.help_seeking)}  "
            f"{_fmt(r.clarity)}  {_fmt(r.retention)}  {_fmt(r.agency_score)}   {flag}"
        )
    print(
        f"{'GROUP (n=' + str(group['n']) + ')':<12} {_fmt(group['think_first'])}  {_fmt(group['reliance'])}  "
        f"{_fmt(group['help_seeking'])}  {_fmt(group['clarity'])}  {_fmt(group['retention'])}  "
        f"{_fmt(group['agency_score'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
