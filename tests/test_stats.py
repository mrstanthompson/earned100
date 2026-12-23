"""Tests for the owner stats counts and page.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest
from datetime import date, datetime, timezone

from app import pages
from app import stats

TODAY = date(2027, 1, 20)
COUNTS = {("2027-01-20", "assessment"): 3, ("2027-01-14", "assessment"): 2,
          ("2026-12-25", "assessment"): 4, ("2027-01-19", "plan"): 1, ("2027-01-20", "other"): 9}


class CountTests(unittest.TestCase):
    def test_daily_rows(self):
        rows = stats.daily_rows(COUNTS, TODAY, days=7)
        self.assertEqual(rows[0], ("2027-01-20", {"assessment": 3, "plan": 0, "card_view": 0}))
        self.assertEqual(rows[1][1]["plan"], 1)
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows[-1][0], "2027-01-14")

    def test_totals(self):
        self.assertEqual(stats.totals(COUNTS, TODAY, 7), {"assessment": 5, "plan": 1, "card_view": 0})
        self.assertEqual(stats.totals(COUNTS, TODAY, 30)["assessment"], 9)
        self.assertEqual(stats.all_time(COUNTS), {"assessment": 9, "plan": 1, "card_view": 0})

    def test_pacific_day(self):
        # 3 AM UTC on Jan 21 is still Jan 20 in California.
        self.assertEqual(stats.today_pacific(datetime(2027, 1, 21, 3, tzinfo=timezone.utc)), date(2027, 1, 20))


class PageTests(unittest.TestCase):
    def test_page(self):
        html = pages.owner_stats_page(stats.daily_rows(COUNTS, TODAY), stats.totals(COUNTS, TODAY, 7),
                                      stats.totals(COUNTS, TODAY, 30), stats.all_time(COUNTS),
                                      {"Members": 4})
        self.assertIn("Only you can see this page", html)
        self.assertIn("Assessments finished", html)
        self.assertIn("<b class=\"big\">5</b>", html)
        self.assertIn("Members", html)

    def test_account_link_only_for_owner(self):
        self.assertIn("/owner/stats", pages.account_page("a@example.com", owner=True))
        self.assertNotIn("/owner/stats", pages.account_page("a@example.com"))


class RouteTests(unittest.TestCase):
    def test_stats_page_checks_owner(self):
        tree = ast.parse(pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "owner_stats")
        first = fn.body[0]
        self.assertEqual(first.value.func.id, "_owner_or_404")

    def test_results_and_plan_count(self):
        text = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
        self.assertIn('count_event("assessment")', text)
        self.assertIn('count_event("plan")', text)


if __name__ == "__main__":
    unittest.main()
