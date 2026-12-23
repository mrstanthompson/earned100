"""Checks that pages with saved data need the owner's key.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest

from app.security import is_admin

PUBLIC = {
    ("get", "/"), ("get", "/privacy"), ("get", "/assessment"), ("post", "/results"),
    ("get", "/assessment/questions"), ("get", "/healthscore/demo"),
    ("get", "/templates"), ("get", "/momentum"),
    ("get", "/calculators"), ("get", "/calculators/emergency-fund"), ("post", "/calculators/emergency-fund"),
    ("get", "/calculators/debt-payoff"), ("post", "/calculators/debt-payoff"),
    ("get", "/calculators/budget"), ("post", "/calculators/budget"),
    ("get", "/favicon.svg"), ("get", "/favicon.ico"),
    ("post", "/reminders"), ("get", "/reminders/stop"), ("post", "/reminders/stop"),
    # Member pages: /account checks the member's own sign-in instead of the owner's key.
    ("get", "/signin"), ("post", "/signin"), ("get", "/signin/verify"), ("post", "/signin/verify"),
    ("get", "/account"), ("post", "/signout"),
    # Wins wall: the wall is public; posting needs a member; review needs the owner's sign-in.
    ("get", "/wins"), ("get", "/wins/new"), ("post", "/wins"), ("post", "/wins/{post_id}/delete"),
    ("get", "/wins/review"), ("post", "/wins/{post_id}/approve"), ("post", "/wins/{post_id}/decline"),
    # Owner stats: needs the owner's sign-in.
    ("get", "/owner/stats"),
    # Shareable score card: public; holds only a score number.
    ("get", "/card"), ("get", "/og/{name}.png"),
    # Cheers and replies: reading is public; cheering and replying need a member; review needs the owner.
    ("get", "/wins/{post_id}"), ("post", "/wins/{post_id}/cheer"), ("post", "/wins/{post_id}/replies"),
    ("post", "/wins/replies/{reply_id}/delete"),
    ("post", "/wins/replies/{reply_id}/approve"), ("post", "/wins/replies/{reply_id}/decline"),
    # Community safety: the rules page is public; reporting needs a member.
    ("get", "/community-rules"), ("get", "/first-aid"), ("get", "/plan"), ("get", "/protect"), ("get", "/learn"), ("get", "/learn/{slug}"), ("get", "/sitemap.xml"), ("get", "/robots.txt"), ("post", "/plan"), ("post", "/wins/{post_id}/report"), ("post", "/wins/replies/{reply_id}/report"),
    # Weekly check-in: private to the signed-in member.
    ("get", "/checkin"), ("post", "/checkin"), ("post", "/checkin/delete"),
    # Saved score history: private to the signed-in member.
    ("post", "/scores/save"), ("get", "/scores"), ("post", "/scores/{score_id}/delete"), ("post", "/scores/delete-all"),
    # Savings goals: private to the signed-in member.
    ("get", "/my-goals"), ("post", "/my-goals"), ("post", "/my-goals/{goal_id}/add"), ("post", "/my-goals/{goal_id}/delete"),
    # Bills: private to the signed-in member.
    ("get", "/my-bills"), ("post", "/my-bills"), ("post", "/my-bills/{bill_id}/paid"), ("post", "/my-bills/{bill_id}/delete"),
    ("post", "/my-bills/reminders"),
    # Monthly report (Plus): private to the signed-in member.
    ("get", "/my-report"), ("post", "/my-report/email"),
}


def routes():
    tree = ast.parse(pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text())
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        for dec in node.decorator_list:
            if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
                    and isinstance(dec.func.value, ast.Name) and dec.func.value.id == "app"):
                method = dec.func.attr
                path = dec.args[0].value
                guarded = any(
                    k.arg == "dependencies" and isinstance(k.value, ast.Name) and k.value.id == "ADMIN_ONLY"
                    for k in dec.keywords
                )
                yield method, path, guarded


class SecurityTests(unittest.TestCase):

    def test_key_must_be_set_and_match(self):
        self.assertTrue(is_admin("secret-key", "secret-key"))
        self.assertFalse(is_admin("wrong", "secret-key"))
        self.assertFalse(is_admin("", "secret-key"))
        self.assertFalse(is_admin("anything", ""))
        self.assertFalse(is_admin("", ""))

    def test_every_non_public_route_needs_the_key(self):
        found = list(routes())
        self.assertGreater(len(found), 20)
        for method, path, guarded in found:
            if (method, path) in PUBLIC:
                self.assertFalse(guarded, f"{method.upper()} {path} should stay public")
            else:
                self.assertTrue(guarded, f"{method.upper()} {path} must need the owner's key")


if __name__ == "__main__":
    unittest.main()
