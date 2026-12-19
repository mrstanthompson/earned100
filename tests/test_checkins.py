"""Checks for the weekly check-in.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest
from datetime import date

from app import checkins, pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
TREE = ast.parse(MAIN)


def fn_source(name):
    return ast.unparse(next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name))


GOOD = ("mostly", "yes", "okay", "auto_save", "")


class CheckinRuleTests(unittest.TestCase):

    def test_week_starts_on_monday(self):
        self.assertEqual(checkins.week_start(date(2026, 12, 19)), date(2026, 12, 14))
        self.assertEqual(checkins.week_start(date(2026, 12, 14)), date(2026, 12, 14))

    def test_clean_checkin(self):
        entry, error = checkins.clean_checkin(*GOOD)
        self.assertIsNone(error)
        self.assertEqual(entry["step"], "auto_save")
        self.assertIsNotNone(checkins.clean_checkin("bogus", *GOOD[1:])[1])
        self.assertIsNotNone(checkins.clean_checkin(*GOOD[:3], "", "")[1])
        self.assertIsNotNone(checkins.clean_checkin(*GOOD[:4], "x" * 281)[1])

    def test_streak(self):
        today = date(2026, 12, 19)
        self.assertEqual(checkins.streak([], today), 0)
        self.assertEqual(checkins.streak(["2026-12-14", "2026-12-07", "2026-11-30"], today), 3)
        self.assertEqual(checkins.streak(["2026-12-07", "2026-11-30"], today), 2)   # this week not done yet
        self.assertEqual(checkins.streak(["2026-12-14", "2026-11-30"], today), 1)   # a gap breaks it
        self.assertEqual(checkins.streak(["2026-11-30"], today), 0)

    def test_encouragement_is_warm_and_never_advice(self):
        for spending in checkins.SPENDING:
            for saved in checkins.SAVED:
                for feeling in checkins.FEELING:
                    lines = checkins.encouragement(
                        {"spending": spending, "saved": saved, "feeling": feeling, "step": "auto_save"}, 3)
                    self.assertTrue(lines)
                    text = " ".join(lines).lower()
                    for word in ("you should", "you must", "failed", "bad"):
                        self.assertNotIn(word, text)
        stressed = checkins.encouragement({"spending": "over", "saved": "not_this_week",
                                           "feeling": "stressed", "step": "auto_save"}, 0)
        self.assertIn("not alone", " ".join(stressed))


class CheckinPageTests(unittest.TestCase):

    def test_form_has_every_question_and_is_private(self):
        html = pages.checkin_page(week_label="Dec 14")
        for name in ("spending", "saved", "feeling", "step", "note"):
            self.assertIn(f'name="{name}"', html)
        self.assertIn("private", html)
        self.assertIn('action="/checkin/delete"', html)

    def test_form_keeps_answers_and_escapes(self):
        html = pages.checkin_page({"spending": "over", "note": "<script>x</script>"})
        self.assertIn('value="over" required checked', html)
        self.assertNotIn("<script>x", html)

    def test_account_panel(self):
        none_yet = pages.account_page("a@b.com", [], checkin={"this_week": None, "streak": 0, "recent": []})
        self.assertIn("Do this week's check-in", none_yet)
        done = pages.account_page("a@b.com", [], checkin={
            "this_week": {"week_start": "2026-12-14", "spending": "mostly", "saved": "yes",
                          "feeling": "okay", "step": "cancel_one", "note": ""},
            "streak": 3, "recent": [{"week_start": "2026-12-07", "spending": "over", "saved": "yes",
                                     "feeling": "okay", "step": "auto_save", "note": "secret"}]})
        self.assertIn("3 weeks in a row", done)
        self.assertIn("Cancel or pause one subscription", done)
        self.assertNotIn("secret", done)          # notes stay on the check-in page

    def test_done_page(self):
        html = pages.checkin_done_page({"step": "meal_plan"}, ["Nice week."])
        self.assertIn(checkins.STEPS["meal_plan"], html)

    def test_privacy(self):
        self.assertIn("Weekly check-ins", pages.privacy_page())


class CheckinRouteTests(unittest.TestCase):

    def test_routes_need_a_member_and_use_their_own_id(self):
        for name in ("checkin_form", "checkin_save", "checkin_delete_all"):
            src = fn_source(name)
            self.assertIn("current_member_record", src, name)
            self.assertIn("WeeklyCheckin.user_id == member[0]", src, name)

    def test_one_checkin_per_week(self):
        self.assertIn("WeeklyCheckin.week_start == week", fn_source("checkin_save"))

    def test_notes_never_logged(self):
        for name in ("checkin_save", "checkin_form"):
            for call in ast.walk(ast.parse(fn_source(name))):
                if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "print":
                    self.assertNotIn("note", ast.unparse(call))

    def test_table_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.weekly_checkin import"),
                        MAIN.index("\ncreate_missing_tables()\n"))


if __name__ == "__main__":
    unittest.main()
