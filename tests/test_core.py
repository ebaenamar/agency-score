import io
import unittest
from pathlib import Path

from agency_score import (
    StudentCounts,
    clarity_score,
    counts_from_csv,
    help_seeking_score,
    reliance_score,
    retention_score,
    score_group,
    score_student,
    think_first_rate,
)

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "example_events.csv"


class TestScores(unittest.TestCase):
    def test_think_first(self):
        self.assertEqual(think_first_rate(8, 10), 80.0)
        self.assertIsNone(think_first_rate(0, 0))

    def test_reliance(self):
        self.assertAlmostEqual(reliance_score(2, 4, 14, 16), 68.75)
        self.assertEqual(reliance_score(1, 2, 0, 0), 50.0)  # only one part available

    def test_help_seeking(self):
        self.assertEqual(help_seeking_score(3, 5), 60.0)
        self.assertIsNone(help_seeking_score(0, 0))

    def test_clarity(self):
        self.assertEqual(clarity_score([6, 5, 6, 3, 3, 3, 7, 7, 6, 7]), 70.0)
        self.assertIsNone(clarity_score([1, 2]))
        with self.assertRaises(ValueError):
            clarity_score([0, 0, 0, 11, 0, 0, 0, 0, 0, 0])

    def test_retention(self):
        self.assertEqual(retention_score(4, 5), 80.0)

    def test_worked_example(self):
        r = score_student(
            StudentCounts(
                "design_A", 10, 8, 4, 2, 16, 14, 5, 3,
                [6, 5, 6, 3, 3, 3, 7, 7, 6, 7], 2, 5, 4, 5,
            )
        )
        self.assertAlmostEqual(r.agency_score, 71.75)
        self.assertEqual(r.retention_change, 40.0)
        self.assertFalse(r.retention_red_flag)

    def test_example_csv(self):
        with open(EXAMPLE, newline="") as f:
            students = counts_from_csv(f)
        reports = {s.student_id: score_student(s) for s in students}
        self.assertAlmostEqual(reports["design_A"].agency_score, 71.75)
        self.assertTrue(reports["plain_chat"].retention_red_flag)
        self.assertEqual(score_group(students)["n"], 2)

    def test_unknown_event(self):
        with self.assertRaises(ValueError):
            counts_from_csv(io.StringIO("student_id,event,value\ns1,oops,\n"))


if __name__ == "__main__":
    unittest.main()
