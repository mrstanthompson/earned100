"""Checks for email sign-in rules, pages and email.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest

from app import auth, mailer, pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()


class SignInRuleTests(unittest.TestCase):

    def test_hash_is_stable_and_hides_the_secret(self):
        secret = auth.new_secret()
        self.assertEqual(auth.hash_secret(secret), auth.hash_secret(secret))
        self.assertNotIn(secret, auth.hash_secret(secret))
        self.assertEqual(len(auth.hash_secret(secret)), 64)
        self.assertNotEqual(auth.new_secret(), auth.new_secret())

    def test_link_works_once_and_only_for_15_minutes(self):
        start = 1_000_000
        expires = auth.link_expiry(start)
        self.assertEqual(expires - start, 15 * 60)
        self.assertTrue(auth.is_usable(expires, 0, start + 60))
        self.assertFalse(auth.is_usable(expires, 1, start + 60))
        self.assertFalse(auth.is_usable(expires, 0, expires))

    def test_three_links_per_15_minutes(self):
        at = 1_000_000
        self.assertFalse(auth.too_many_recent([at - 10, at - 20], at))
        self.assertTrue(auth.too_many_recent([at - 10, at - 20, at - 30], at))
        self.assertFalse(auth.too_many_recent([at - 1000, at - 2000, at - 3000], at))

    def test_cookie_is_locked_down(self):
        c = auth.cookie_settings()
        self.assertTrue(c["httponly"])
        self.assertTrue(c["secure"])
        self.assertEqual(c["samesite"], "lax")
        self.assertEqual(c["max_age"], 30 * 24 * 3600)


class SignInPageTests(unittest.TestCase):

    def test_pages_escape_input(self):
        self.assertNotIn("<script>", pages.signin_page("bad", "<script>x</script>"))
        self.assertNotIn("<script>", pages.signin_confirm_page("<script>"))
        self.assertNotIn("<script>", pages.account_page("<script>@x.com"))

    def test_confirm_page_needs_a_button_press(self):
        html = pages.signin_confirm_page("abc")
        self.assertIn('method="post"', html)
        self.assertIn('action="/signin/verify"', html)

    def test_sent_page_does_not_reveal_accounts(self):
        self.assertIn("If that address can sign in", pages.signin_sent_page())

    def test_nav_and_privacy_mention_accounts(self):
        self.assertIn('href="/account"', pages.home_page())
        self.assertIn("one-time email link", pages.privacy_page())

    def test_signin_email(self):
        msg = mailer.build_signin_email("https://earned100.com/signin/verify?token=abc")
        self.assertIn("https://earned100.com/signin/verify?token=abc", msg["text"])
        self.assertIn("15 minutes", msg["html"])
        self.assertEqual(msg["headers"], {})


class SignInRouteTests(unittest.TestCase):

    def test_only_hashes_are_saved(self):
        self.assertIn("token_hash=auth.hash_secret(secret)", MAIN)
        self.assertIn("token_hash=auth.hash_secret(cookie)", MAIN)
        tables = pathlib.Path(__file__).resolve().parents[1].joinpath("app/models/auth_tables.py").read_text()
        self.assertNotIn("token =", tables)

    def test_account_page_checks_the_session(self):
        tree = ast.parse(MAIN)
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "account")
        self.assertIn("current_member", ast.unparse(fn))

    def test_tables_are_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.auth_tables import"),
                        MAIN.index("\ncreate_missing_tables()\n"))

    def test_logs_never_hold_the_email_or_link(self):
        tree = ast.parse(MAIN)
        for name in ("signin_request", "signin_verify"):
            fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
            for call in ast.walk(fn):
                if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "print":
                    text = ast.unparse(call)
                    for word in ("cleaned", "email", "link", "secret", "token"):
                        self.assertNotIn("{" + word, text, f"{name} logs {word}")


if __name__ == "__main__":
    unittest.main()
