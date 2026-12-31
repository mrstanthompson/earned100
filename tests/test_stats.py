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
        self.assertEqual(rows[0], ("2027-01-20", {"visitor": 0, "page_view": 0, "from_outside": 0, "assessment": 3, "plan": 0, "card_view": 0}))
        self.assertEqual(rows[1][1]["plan"], 1)
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows[-1][0], "2027-01-14")

    def test_totals(self):
        self.assertEqual(stats.totals(COUNTS, TODAY, 7), {"visitor": 0, "page_view": 0, "from_outside": 0, "assessment": 5, "plan": 1, "card_view": 0})
        self.assertEqual(stats.totals(COUNTS, TODAY, 30)["assessment"], 9)
        self.assertEqual(stats.all_time(COUNTS), {"visitor": 0, "page_view": 0, "from_outside": 0, "assessment": 9, "plan": 1, "card_view": 0})

    def test_pacific_day(self):
        # 3 AM UTC on Jan 21 is still Jan 20 in California.
        self.assertEqual(stats.today_pacific(datetime(2027, 1, 21, 3, tzinfo=timezone.utc)), date(2027, 1, 20))


class VisitTests(unittest.TestCase):
    UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Safari/605.1"

    def test_counts_a_person_viewing_a_page(self):
        self.assertTrue(stats.is_counted_visit("GET", "/learn", 200, "text/html; charset=utf-8", self.UA))

    def test_skips_bots_files_errors_and_owner_pages(self):
        self.assertFalse(stats.is_counted_visit("GET", "/learn", 200, "text/html", "Googlebot/2.1"))
        self.assertFalse(stats.is_counted_visit("GET", "/learn", 200, "text/html", ""))
        self.assertFalse(stats.is_counted_visit("GET", "/og/building.png", 200, "image/png", self.UA))
        self.assertFalse(stats.is_counted_visit("GET", "/nope", 404, "text/html", self.UA))
        self.assertFalse(stats.is_counted_visit("POST", "/results", 200, "text/html", self.UA))
        self.assertFalse(stats.is_counted_visit("GET", "/owner/stats", 200, "text/html", self.UA))
        self.assertFalse(stats.is_counted_visit("GET", "/sitemap.xml", 200, "application/xml", self.UA))

    def test_new_visitor_once_a_day(self):
        self.assertTrue(stats.is_new_visitor_today("", "2027-01-20"))
        self.assertTrue(stats.is_new_visitor_today("2027-01-19", "2027-01-20"))
        self.assertFalse(stats.is_new_visitor_today("2027-01-20", "2027-01-20"))

    def test_visit_cookie_holds_only_the_date(self):
        text = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
        self.assertIn("response.set_cookie(site_stats.VISIT_COOKIE, today,", text)

    def test_came_from_outside(self):
        self.assertTrue(stats.came_from_outside("https://www.google.com/"))
        self.assertTrue(stats.came_from_outside("https://l.facebook.com/l.php?u=x"))
        self.assertFalse(stats.came_from_outside("https://earned100.com/learn"))
        self.assertFalse(stats.came_from_outside("https://www.earned100.com/"))
        self.assertFalse(stats.came_from_outside(""))
        self.assertFalse(stats.came_from_outside("not a url"))

    def test_middleware_stores_only_counts(self):
        text = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
        start = text.index("async def count_page_visits")
        body = text[start:text.index("@app.get(\"/owner/stats\"", start)]
        self.assertIn('count_event("page_view")', body)
        self.assertNotIn("print(f\"Visit", body.replace("Visit count skipped", ""))
        for leak in ("client.host", "x-forwarded-for", "referer\")" + ")"):
            self.assertNotIn(leak, body.lower())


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
