"""Tests for the monthly reminder signup rules and pages.

Run with:  python -m unittest discover tests
"""

import os
import unittest
from unittest import mock

from app import pages, reminders
from app.scoring import CATEGORIES, score_answers

BEST = {c.field: max(c.choices, key=lambda ch: ch.points).key for c in CATEGORIES}


class EmailTests(unittest.TestCase):

    def test_valid_emails_are_cleaned(self):
        self.assertEqual(reminders.clean_email("  Stan.T+e100@Example.COM "), "stan.t+e100@example.com")
        self.assertEqual(reminders.clean_email("a@b.co"), "a@b.co")

    def test_bad_emails_are_rejected(self):
        for bad in ["", None, "no-at-sign", "a@b", "a b@c.com", "@example.com",
                    "=cmd@example.com", "-x@example.com", "a,b@example.com", '"q"@example.com',
                    "x" * 65 + "@example.com"]:
            self.assertIsNone(reminders.clean_email(bad), bad)

    def test_tokens_are_long_and_unique(self):
        tokens = {reminders.new_token() for _ in range(100)}
        self.assertEqual(len(tokens), 100)
        self.assertTrue(all(len(t) >= 30 for t in tokens))


class SignupSwitchTests(unittest.TestCase):

    def test_signup_only_shows_with_a_database(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(reminders.signups_enabled())
        with mock.patch.dict(os.environ, {"DATABASE_URL": "postgresql://x"}, clear=True):
            self.assertTrue(reminders.signups_enabled())

    def test_results_page_form_follows_the_switch(self):
        result = score_answers(BEST)
        self.assertNotIn('action="/reminders"', pages.results_page(result))
        self.assertIn('action="/reminders"', pages.results_page(result, signup=True))


class ReminderPageTests(unittest.TestCase):

    def test_form_needs_consent_and_escapes_input(self):
        html = pages.reminder_signup_page("Please enter a valid email address.", '<x>"')
        self.assertIn('name="consent" value="yes" required', html)
        self.assertNotIn('<x>"', html)

    def test_stop_page_uses_a_button_not_a_link(self):
        html = pages.stop_confirm_page('abc"<')
        self.assertIn('method="post"', html)
        self.assertIn('value="abc&quot;&lt;"', html)

    def test_error_page_is_friendly(self):
        html = pages.reminder_error_page()
        self.assertIn("try again", html)
        self.assertNotIn("Traceback", html)

    def test_privacy_page_explains_reminders(self):
        self.assertIn("Monthly reminders", pages.privacy_page())


if __name__ == "__main__":
    unittest.main()
