"""Checks for the 30-day action plan.

Run with:  python -m unittest discover tests
"""

import json
import pathlib
import re
import unittest

from app import pages
from app.plan import CHECKIN_DAYS, PLAN_DAYS, build_plan
from app.scoring import CATEGORIES

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()

LOW = dict(savings="under_500", savings_rate="0", debt_health="behind",
           budgeting="never", credit_score="unknown", investing="none")
MID = dict(savings="1_to_2m", savings_rate="6_10", debt_health="minimums",
           budgeting="sometimes", credit_score="670_739", investing="started")
TOP = dict(savings="6m_plus", savings_rate="20_plus", debt_health="free",
           budgeting="always", credit_score="800_plus", investing="automated")


class PlanTests(unittest.TestCase):

    def test_every_plan_has_thirty_days_in_order(self):
        for answers in (LOW, MID, TOP):
            _, days = build_plan(answers)
            self.assertEqual([d["day"] for d in days], list(range(1, PLAN_DAYS + 1)))
            for d in days:
                self.assertTrue(d["text"])

    def test_weekly_checkins_and_last_day_retake(self):
        _, days = build_plan(MID)
        for n in CHECKIN_DAYS:
            self.assertEqual(days[n - 1]["area"], "Check-in")
            self.assertEqual(days[n - 1]["link"], "/checkin")
        self.assertEqual(days[-1]["link"], "/assessment")

    def test_biggest_gap_comes_first(self):
        _, days = build_plan(LOW)
        self.assertEqual(days[1]["area"], "Safety")
        areas = {d["area"] for d in days}
        for cat in CATEGORIES:
            self.assertIn(cat.name, areas)

    def test_no_step_repeats_in_a_month(self):
        for answers in (LOW, MID, TOP):
            _, days = build_plan(answers)
            steps = [d["text"] for d in days if d["area"] not in ("Check-in", "Rest")]
            self.assertEqual(len(steps), len(set(steps)))

    def test_top_score_gets_keep_going_steps_and_rest_days(self):
        _, days = build_plan(TOP)
        areas = [d["area"] for d in days]
        self.assertIn("Keep going", areas)
        self.assertIn("Rest", areas)
        self.assertNotIn("Safety", areas)

    def test_bad_answers_are_refused(self):
        with self.assertRaises(ValueError):
            build_plan(dict(LOW, savings="lots"))
        with self.assertRaises(ValueError):
            build_plan({})

    def test_links_stay_on_site_or_go_to_the_official_credit_report_site(self):
        for answers in (LOW, MID, TOP):
            _, days = build_plan(answers)
            for d in days:
                if d["link"]:
                    self.assertTrue(d["link"].startswith("/") or
                                    d["link"] == "https://www.annualcreditreport.com/", d["link"])

    def test_plan_page_embeds_safe_json(self):
        result, days = build_plan(MID)
        days[0]["text"] = "</script><b>"
        html = pages.plan_page(result, days)
        self.assertNotIn("</script><b>", html)
        match = re.search(r"var fresh = (\{.*?\});\n", html)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data["days"][0]["text"], "</script><b>")
        self.assertEqual(len(data["days"]), 30)

    def test_saved_plan_page_has_no_answers(self):
        html = pages.plan_page()
        self.assertIn("var fresh = null;", html)
        self.assertIn("kept only in this browser", html)

    def test_results_page_offers_the_plan_with_hidden_answers(self):
        result = {"score": 40, "level": "Steadying", "level_meaning": "x",
                  "categories": [], "next_moves": []}
        html = pages.results_page(result, answers=MID)
        self.assertIn('action="/plan" method="post"', html)
        self.assertIn('name="savings" value="1_to_2m"', html)

    def test_routes(self):
        self.assertIn('@app.get("/plan", response_class=HTMLResponse)', MAIN)
        self.assertIn('@app.post("/plan", response_class=HTMLResponse)', MAIN)
        self.assertIn("action_plan.build_plan(answers)", MAIN)


if __name__ == "__main__":
    unittest.main()
