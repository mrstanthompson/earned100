"""Checks that keep the community safe for members 13 and older.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest

from app import pages, wins

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
TREE = ast.parse(MAIN)


def fn_source(name):
    return ast.unparse(next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name))


BLOCKED = [
    "snap me at jen22", "my insta is jenny", "follow me @jenny", "add me on discord", "dm me",
    "text me 555-1234", "call (559) 555-0123", "jen at gmail", "email me jen@example.com",
    "visit jen dot com", "see https://example.com", "my tiktok has tips",
    "I live in Fresno", "we live near the lake", "123 Main St", "my zip is 93701",
    "I go to Lincoln High", "my school has a club", "class of 2029", "I'm 14 years old",
    "my birthday is May 3", "my full name is Jen Smith", "want to meet up", "let's hang out",
]
ALLOWED = [
    "Paid off my first credit card after 18 months!", "Saved my first $500 emergency fund",
    "Took 3 side jobs in 2026 and stuck to a budget", "Moved up to Momentum level",
    "I learned to track spending every Sunday", "My credit score went up 40 points",
    "We picked up steam this year and finally caught up",
]


class ContactAndPlaceTests(unittest.TestCase):

    def test_contact_and_place_details_are_blocked(self):
        for text in BLOCKED:
            self.assertIsNotNone(wins.private_info_problem(text), text)
            self.assertIsNotNone(wins.clean_reply(text, "Sam")[1], text)
            self.assertIsNotNone(wins.clean_post("small_win", "My win", text, "Sam", "")[1], text)
            self.assertIsNotNone(wins.clean_post("small_win", text, "My story", "Sam", "")[1], text)

    def test_ordinary_stories_are_fine(self):
        for text in ALLOWED:
            self.assertIsNone(wins.private_info_problem(text), text)

    def test_names_are_one_word(self):
        for ok in ("Stan", "Jo-Anne", "O'Neil", "José"):
            self.assertIsNone(wins.name_problem(ok), ok)
        for bad in ("Stan Thompson", "jen22", "@jen", "", "x" * 21, "Snapchat"):
            self.assertIsNotNone(wins.name_problem(bad), bad)


class AgeAndReportTests(unittest.TestCase):

    def test_signin_asks_for_age(self):
        html = pages.signin_page()
        self.assertIn('name="age_ok" value="yes" required', html)
        self.assertIn("13 or older", html)
        self.assertIn("age_ok != 'yes'", fn_source("signin_request"))

    def test_age_is_checked_before_anything_is_saved(self):
        src = fn_source("signin_request")
        self.assertLess(src.index("age_ok != 'yes'"), src.index("SessionLocal()"))

    def test_report_hides_and_needs_a_member(self):
        src = fn_source("_report")
        self.assertIn("current_member", src)
        self.assertIn("wins.PENDING", src)
        for name in ("win_report", "win_reply_report"):
            self.assertIn("_report(", fn_source(name))

    def test_report_buttons_show_for_members(self):
        post = {"id": 4, "post_type": "small_win", "title": "t", "body": "b", "display_name": "Ana",
                "level": "", "created_at": 0, "status": "approved"}
        self.assertIn('action="/wins/4/report"', pages.wins_page([post], signed_in=True))
        self.assertNotIn("/report", pages.wins_page([post], signed_in=False))

    def test_rules_and_privacy(self):
        rules = pages.community_rules_page()
        self.assertIn("no private messages", rules)
        self.assertIn("13 and older", pages.privacy_page())

    def test_no_private_messages_or_profiles(self):
        for path in ("/messages", "/dm", "/profile", "/users/{", "/follow", "/upload"):
            self.assertNotIn(f'"{path}', MAIN.replace('@app.get("/users", dependencies=ADMIN_ONLY)', "")
                             .replace('@app.post("/users", dependencies=ADMIN_ONLY)', ""), path)


if __name__ == "__main__":
    unittest.main()
