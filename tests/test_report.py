"""Tests for the Earned100 Plus monthly progress report.

Run with:  python -m unittest discover tests
"""

import json
import unittest
from datetime import date

from app import pages
from app import report as rp

TODAY = date(2027, 1, 20)


def score(on, value, parts=None):
    return {"saved_on": on, "score": value, "level": "Building",
            "parts": json.dumps(parts or {"Safety": 10, "Cash Flow": 5, "Debt Health": 20})}


SCORES = [score("2027-01-15", 58), score("2027-01-02", 55), score("2026-12-10", 50)]
WEEKS = [{"week_start": "2027-01-04", "saved": "yes"}, {"week_start": "2027-01-11", "saved": "no"},
         {"week_start": "2026-12-28", "saved": "yes"}]
GOALS = [{"name": "Starter fund", "target_cents": 100000, "saved_cents": 100000, "completed_on": "2027-01-12"},
         {"name": "Car", "target_cents": 500000, "saved_cents": 2000, "completed_on": ""}]
ENTRIES = [{"amount_cents": 2500, "logged_on": "2027-01-03"}, {"amount_cents": -500, "logged_on": "2027-01-09"},
           {"amount_cents": 9000, "logged_on": "2026-12-20"}]
BILLS = [{"paid_month": "2027-01"}, {"paid_month": "2026-12"}, {"paid_month": ""}]


class MonthTests(unittest.TestCase):
    def test_parse_month(self):
        self.assertEqual(rp.parse_month("2026-11", TODAY), (2026, 11))
        self.assertEqual(rp.parse_month("2025-01", TODAY), (2027, 1))
        self.assertEqual(rp.parse_month("junk", TODAY), (2027, 1))
        self.assertEqual(rp.previous_month(TODAY), (2026, 12))
        self.assertEqual(len(rp.recent_months(TODAY)), rp.MONTHS_BACK + 1)


class ReportTests(unittest.TestCase):
    def test_january(self):
        r = rp.build_report(2027, 1, SCORES, WEEKS, GOALS, ENTRIES, BILLS)
        self.assertEqual(r["label"], "January 2027")
        self.assertEqual(r["latest"]["score"], 58)
        self.assertEqual(r["change"], 8)          # newest in January vs newest before it
        self.assertEqual(r["checkins"], 2)
        self.assertEqual(r["saved_weeks"], 1)
        self.assertEqual(r["goal_added_cents"], 2000)
        self.assertEqual(r["goals_reached"], ["Starter fund"])
        self.assertEqual((r["bills_paid"], r["bills_total"]), (1, 3))
        lines = rp.highlights(r)
        self.assertIn("up 8 points", lines[0])
        self.assertIn("You added $20 to your savings goals.", lines)
        self.assertIn("You reached your goal: Starter fund.", lines)

    def test_month_without_new_score(self):
        r = rp.build_report(2026, 11, SCORES, WEEKS, GOALS, ENTRIES, BILLS)
        self.assertIsNone(r["latest"])
        self.assertIn("Save a score", rp.score_line(r))
        self.assertIn("No weekly check-ins", rp.highlights(r)[1])

    def test_first_score(self):
        r = rp.build_report(2026, 12, SCORES, WEEKS, GOALS, ENTRIES, BILLS)
        self.assertIsNone(r["change"])
        self.assertIn("Save one next month", rp.score_line(r))
        self.assertEqual(r["checkins"], 1)   # week of Dec 28 starts in December

    def test_next_steps_pick_biggest_gaps(self):
        steps = rp.next_steps({"Safety": 25, "Cash Flow": 0, "Debt Health": 15, "Credit Health": 2})
        self.assertEqual([s["area"] for s in steps], ["Cash Flow", "Credit Health", "Debt Health"])
        self.assertEqual(rp.next_steps({"Safety": 25}), [])

    def test_email_holds_no_goal_or_bill_details(self):
        r = rp.build_report(2027, 1, SCORES, WEEKS, GOALS, ENTRIES, BILLS)
        msg = rp.build_email(r)
        self.assertEqual(msg["subject"], "Your Earned100 report for January 2027")
        self.assertNotIn("Starter fund", msg["text"] + msg["html"])
        self.assertNotIn("$20", msg["text"])
        self.assertIn("https://earned100.com/my-report?month=2027-01", msg["text"])
        self.assertIn("turn them off", msg["text"])


class PageTests(unittest.TestCase):
    def test_report_page(self):
        r = rp.build_report(2027, 1, SCORES, WEEKS, GOALS, ENTRIES, BILLS)
        html = pages.report_page(r, rp.recent_months(TODAY), False)
        self.assertIn("Your January 2027 report", html)
        self.assertIn('<option value="2027-01" selected>', html)
        self.assertIn("Turn report emails on", html)
        self.assertIn("not financial advice", html)

    def test_names_are_escaped(self):
        goals = [{"name": "<i>x</i>", "target_cents": 1, "saved_cents": 1, "completed_on": "2027-01-02"}]
        r = rp.build_report(2027, 1, SCORES, WEEKS, goals, ENTRIES, BILLS)
        html = pages.report_page(r, rp.recent_months(TODAY), True)
        self.assertNotIn("<i>x</i>", html)
        self.assertIn("Turn report emails off", html)

    def test_account_tile_only_with_plus(self):
        self.assertNotIn("/my-report", pages.account_page("a@example.com"))
        self.assertIn("/my-report", pages.account_page("a@example.com", plus=True))

    def test_locked_page(self):
        self.assertIn("coming soon", pages.report_locked_page(True))
        self.assertNotIn("Plus", pages.report_locked_page(False))


if __name__ == "__main__":
    unittest.main()
