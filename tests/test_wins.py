"""Checks for the wins wall rules, pages and routes.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest

from app import pages, wins

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
TREE = ast.parse(MAIN)


def fn_source(name):
    fn = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.unparse(fn)


GOOD = ("small_win", "Built my first emergency fund", "Took six months of small transfers.", "Stan", "Steadying")


class WinRuleTests(unittest.TestCase):

    def test_good_post_is_cleaned(self):
        post, error = wins.clean_post(*GOOD)
        self.assertIsNone(error)
        self.assertEqual(post["display_name"], "Stan")
        self.assertEqual(post["level"], "Steadying")

    def test_missing_or_unknown_fields(self):
        self.assertIsNotNone(wins.clean_post("bogus", *GOOD[1:])[1])
        self.assertIsNotNone(wins.clean_post("small_win", "", "story", "Stan", "")[1])
        self.assertIsNotNone(wins.clean_post(*GOOD[:4], "Millionaire")[1])
        self.assertIsNotNone(wins.clean_post("small_win", "t", "x" * 1001, "Stan", "")[1])

    def test_private_details_are_refused(self):
        for text in ("My card 4111 1111 1111 1111", "call 555-123-4567", "email me at a@b.com",
                     "see https://example.com", "visit mysite.com"):
            self.assertIsNotNone(wins.clean_post("small_win", "Win", text, "Stan", "")[1], text)

    def test_ordinary_numbers_are_fine(self):
        self.assertIsNone(wins.clean_post("milestone", "Debt free in 2026",
                                          "Took 18 months and 3 side jobs.", "Stan", "")[1])

    def test_daily_limit(self):
        self.assertFalse(wins.too_many_today([100, 200], 1000))
        self.assertTrue(wins.too_many_today([100, 200, 300], 1000))
        self.assertFalse(wins.too_many_today([1, 2, 3], 200000))

    def test_owner_check(self):
        self.assertTrue(wins.is_owner("Owner@Example.com", "owner@example.com"))
        self.assertTrue(wins.is_owner("b@x.com", "a@x.com, b@x.com"))
        self.assertFalse(wins.is_owner("a@x.com", ""))
        self.assertFalse(wins.is_owner(None, "a@x.com"))
        self.assertFalse(wins.is_owner("evil@x.com", "a@x.com"))


class WinPageTests(unittest.TestCase):

    def test_wall_escapes_and_hides_email(self):
        post = {"id": 1, "post_type": "small_win", "title": "<b>t</b>", "body": "<script>x</script>",
                "display_name": "<i>S</i>", "level": "", "created_at": 1766131200, "status": "approved"}
        html = pages.wins_page([post])
        self.assertNotIn("<script>x", html)
        self.assertNotIn("<b>t</b>", html)
        self.assertIn("Sign in to share a win", html)
        self.assertIn("Share a win", pages.wins_page([], signed_in=True))

    def test_nav_and_privacy(self):
        self.assertIn('href="/wins"', pages.home_page())
        self.assertIn("Wins wall", pages.privacy_page())

    def test_review_buttons_post(self):
        post = {"id": 7, "post_type": "milestone", "title": "t", "body": "b", "display_name": "S",
                "level": "", "created_at": 0, "status": "pending"}
        html = pages.win_review_page([post])
        self.assertIn('action="/wins/7/approve" method="post"', html)
        self.assertIn('action="/wins/7/decline" method="post"', html)

    def test_account_shows_review_only_to_owner(self):
        self.assertIn("/wins/review", pages.account_page("a@b.com", [], owner=True))
        self.assertNotIn("/wins/review", pages.account_page("a@b.com", [], owner=False))


class WinRouteTests(unittest.TestCase):

    def test_wall_shows_only_approved_posts(self):
        self.assertIn("wins.APPROVED", fn_source("wins_wall"))

    def test_new_posts_wait_for_review(self):
        self.assertIn("status=wins.PENDING", fn_source("win_submit"))

    def test_member_routes_need_sign_in(self):
        for name in ("win_form", "win_submit", "win_delete"):
            self.assertIn("current_member", fn_source(name), name)

    def test_delete_only_own_posts(self):
        self.assertIn("WinPost.user_id == member[0]", fn_source("win_delete"))

    def test_owner_routes_check_owner(self):
        self.assertIn("_owner_or_404", fn_source("win_review"))
        self.assertIn("_owner_or_404", fn_source("_set_status"))
        for name in ("win_approve", "win_decline"):
            self.assertIn("_set_status", fn_source(name))

    def test_table_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.win_post import"),
                        MAIN.index("\ncreate_missing_tables()\n"))


if __name__ == "__main__":
    unittest.main()
