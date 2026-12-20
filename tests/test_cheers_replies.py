"""Checks for cheers and replies on the wins wall.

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


def route_order():
    for node in TREE.body:
        if isinstance(node, ast.FunctionDef):
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and getattr(dec.func, "attr", "") == "get":
                    yield dec.args[0].value


POST = {"id": 3, "post_type": "milestone", "title": "Debt free", "body": "Finally!", "display_name": "Ana",
        "level": "Building", "created_at": 1766131200, "status": "approved", "cheers": 1, "replies": 2}
REPLY = {"id": 9, "post_id": 3, "user_id": 5, "display_name": "Sam", "body": "So proud of you!",
         "status": "approved", "created_at": 1766131300}


class ReplyRuleTests(unittest.TestCase):

    def test_good_reply(self):
        reply, error = wins.clean_reply("  So proud of you!  ", "Sam")
        self.assertIsNone(error)
        self.assertEqual(reply["body"], "So proud of you!")

    def test_bad_replies(self):
        self.assertIsNotNone(wins.clean_reply("", "Sam")[1])
        self.assertIsNotNone(wins.clean_reply("hi", "")[1])
        self.assertIsNotNone(wins.clean_reply("x" * 501, "Sam")[1])
        self.assertIsNotNone(wins.clean_reply("text me 555-123-4567", "Sam")[1])
        self.assertIsNotNone(wins.clean_reply("check mysite.com", "Sam")[1])

    def test_daily_reply_limit(self):
        self.assertFalse(wins.too_many_replies_today([100] * 9, 1000))
        self.assertTrue(wins.too_many_replies_today([100] * 10, 1000))


class CheerReplyPageTests(unittest.TestCase):

    def test_wall_shows_counts_and_cheer_button(self):
        html = pages.wins_page([POST], signed_in=True)
        self.assertIn('action="/wins/3/cheer" method="post"', html)
        self.assertIn("1 cheer<", html)
        self.assertIn("2 replies, add yours", html)
        self.assertIn("Sign in to cheer", pages.wins_page([POST], signed_in=False))

    def test_detail_page(self):
        html = pages.win_detail_page(POST, [REPLY], signed_in=True, my_user_id=5)
        self.assertIn("So proud of you!", html)
        self.assertIn('action="/wins/3/replies"', html)
        self.assertIn('action="/wins/replies/9/delete"', html)      # own reply
        other = pages.win_detail_page(POST, [REPLY], signed_in=True, my_user_id=6)
        self.assertNotIn("/wins/replies/9/delete", other)
        self.assertIn("Sign in to reply", pages.win_detail_page(POST, [], signed_in=False))

    def test_detail_escapes(self):
        bad = dict(REPLY, body="<script>x</script>", display_name="<b>n</b>")
        html = pages.win_detail_page(POST, [bad])
        self.assertNotIn("<script>x", html)
        self.assertNotIn("<b>n</b>", html)

    def test_review_lists_replies(self):
        html = pages.win_review_page([], [dict(REPLY, status="pending", post_title="Debt free")])
        self.assertIn('action="/wins/replies/9/approve"', html)
        self.assertIn('action="/wins/replies/9/decline"', html)


class CheerReplyRouteTests(unittest.TestCase):

    def test_member_routes_need_sign_in(self):
        for name in ("win_cheer", "win_reply", "win_reply_delete"):
            self.assertIn("current_member", fn_source(name), name)

    def test_replies_wait_for_review(self):
        self.assertIn("status=wins.PENDING", fn_source("win_reply"))
        self.assertIn("wins.APPROVED", fn_source("_detail"))

    def test_only_approved_posts_get_cheers_or_replies(self):
        for name in ("win_cheer", "win_reply", "_detail"):
            self.assertIn("_approved_post", fn_source(name), name)

    def test_delete_only_own_replies(self):
        self.assertIn("WinReply.user_id == member[0]", fn_source("win_reply_delete"))

    def test_owner_routes(self):
        self.assertIn("_owner_or_404", fn_source("_set_reply_status"))

    def test_deleting_a_post_removes_its_replies(self):
        self.assertIn("WinReply.post_id == post_id", fn_source("win_delete"))

    def test_fixed_paths_come_before_the_post_page(self):
        order = list(route_order())
        self.assertLess(order.index("/wins/new"), order.index("/wins/{post_id}"))
        self.assertLess(order.index("/wins/review"), order.index("/wins/{post_id}"))

    def test_tables_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.win_extras import"),
                        MAIN.index("\ncreate_missing_tables()\n"))


if __name__ == "__main__":
    unittest.main()
