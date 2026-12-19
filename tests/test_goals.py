"""Checks for savings goals.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest
from datetime import date

from app import goals, pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
TREE = ast.parse(MAIN)
TODAY = date(2026, 12, 19)


def fn_source(name):
    return ast.unparse(next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name))


GOAL = {"id": 4, "kind": "emergency_fund", "name": "Emergency fund", "target_cents": 100000,
        "saved_cents": 25000, "target_date": "2027-06-30", "completed_on": ""}


class GoalRuleTests(unittest.TestCase):

    def test_clean_goal(self):
        goal, error = goals.clean_goal("savings", "  Car   fund ", "$1,250.50", "", TODAY)
        self.assertIsNone(error)
        self.assertEqual(goal["name"], "Car fund")
        self.assertEqual(goal["target_cents"], 125050)
        self.assertEqual(goals.clean_goal("emergency_fund", "", "1000", "", TODAY)[0]["name"], "Emergency fund")

    def test_bad_goals(self):
        self.assertIsNotNone(goals.clean_goal("bogus", "x", "100", "", TODAY)[1])
        self.assertIsNotNone(goals.clean_goal("savings", "x", "0", "", TODAY)[1])
        self.assertIsNotNone(goals.clean_goal("savings", "x", "abc", "", TODAY)[1])
        self.assertIsNotNone(goals.clean_goal("savings", "x" * 61, "100", "", TODAY)[1])
        self.assertIsNotNone(goals.clean_goal("savings", "x", "100", "2026-12-01", TODAY)[1])
        self.assertIsNotNone(goals.clean_goal("savings", "x", "100", "not a date", TODAY)[1])

    def test_amounts(self):
        self.assertEqual(goals.clean_amount("50")[0], 5000)
        self.assertEqual(goals.clean_amount("-20.50")[0], -2050)
        self.assertIsNotNone(goals.clean_amount("")[1])
        self.assertIsNotNone(goals.clean_amount("0")[1])

    def test_percent_and_dollars(self):
        self.assertEqual(goals.percent(25000, 100000), 25)
        self.assertEqual(goals.percent(150000, 100000), 100)
        self.assertEqual(goals.dollars(125050), "$1,250.50")
        self.assertEqual(goals.dollars(100000), "$1,000")

    def test_plan_line(self):
        self.assertIn("About $125 a month gets you there by June 2027", goals.plan_line(GOAL, TODAY))
        self.assertEqual(goals.plan_line(dict(GOAL, target_date=""), TODAY), "$750 to go.")
        self.assertIn("reached", goals.plan_line(dict(GOAL, saved_cents=100000), TODAY))
        self.assertIn("passed", goals.plan_line(GOAL, date(2027, 7, 1)))


class GoalPageTests(unittest.TestCase):

    def test_goals_page(self):
        html = pages.goals_page([GOAL], TODAY)
        self.assertIn('action="/my-goals/4/add"', html)
        self.assertIn('action="/my-goals/4/delete"', html)
        self.assertIn("25%", html)
        self.assertIn("private", html)

    def test_goal_limit_hides_form(self):
        five = [dict(GOAL, id=i) for i in range(goals.MAX_ACTIVE)]
        self.assertNotIn('action="/my-goals" method="post"', pages.goals_page(five, TODAY))
        self.assertIn('action="/my-goals" method="post"', pages.goals_page([GOAL], TODAY))

    def test_reached_goal(self):
        done = dict(GOAL, saved_cents=100000, completed_on="2026-12-19")
        html = pages.goals_page([done], TODAY)
        self.assertIn("Goals you've reached", html)
        self.assertNotIn("/my-goals/4/add", html)
        self.assertIn("Share this win", pages.goal_reached_page(done))

    def test_escapes(self):
        html = pages.goals_page([dict(GOAL, name="<script>x</script>")], TODAY, values={"name": "<b>"})
        self.assertNotIn("<script>x", html)

    def test_account_tile_and_privacy(self):
        self.assertIn("See my goals", pages.account_page("a@b.com", [], goals=[GOAL]))
        self.assertIn("Set a goal", pages.account_page("a@b.com", [], goals=[]))
        self.assertIn("Savings goals", pages.privacy_page())


class GoalRouteTests(unittest.TestCase):

    def test_routes_need_a_member_and_use_their_own_id(self):
        for name in ("goals_home", "goal_create", "goal_add", "goal_delete"):
            self.assertIn("current_member_record", fn_source(name), name)
        for name in ("goal_add", "goal_delete"):
            self.assertIn("MemberGoal.user_id == member[0]", fn_source(name), name)
        self.assertIn("user_id=member[0]", fn_source("goal_create"))

    def test_active_goal_limit_checked_on_server(self):
        self.assertIn("member_goals.MAX_ACTIVE", fn_source("goal_create"))

    def test_paths_avoid_old_goal_routes(self):
        self.assertNotIn('"/goals/new"', MAIN)

    def test_tables_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.member_goal import"),
                        MAIN.index("\ncreate_missing_tables()\n"))


if __name__ == "__main__":
    unittest.main()
