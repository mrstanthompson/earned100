"""Tests for the monthly reminder email (no network)."""

import unittest

from app import mailer


class ReminderEmailTests(unittest.TestCase):

    def test_email_has_assessment_link_and_stop_link(self):
        msg = mailer.build_reminder_email("tok123")
        self.assertIn("https://earned100.com/assessment", msg["text"])
        self.assertIn("https://earned100.com/reminders/stop?token=tok123", msg["text"])
        self.assertIn("reminders/stop?token=tok123", msg["html"])
        self.assertIn("not personalized investment, tax or legal advice", msg["text"])

    def test_one_click_unsubscribe_headers(self):
        h = mailer.build_reminder_email("tok123")["headers"]
        self.assertEqual(h["List-Unsubscribe"], "<https://earned100.com/reminders/stop?token=tok123>")
        self.assertEqual(h["List-Unsubscribe-Post"], "List-Unsubscribe=One-Click")

    def test_send_all_counts_and_respects_limit(self):
        calls = []

        def fake_send(to, msg):
            calls.append(to)
            return to != "bad@example.com"

        subs = [("a@example.com", "t1"), ("bad@example.com", "t2"), ("c@example.com", "t3")]
        result = mailer.send_all(subs, send=fake_send, pause=0, limit=2)
        self.assertEqual(calls, ["a@example.com", "bad@example.com"])
        self.assertEqual(result, {"sent": 1, "failed": 1, "not_sent_over_limit": 1})

    def test_default_limit_stays_under_free_plan(self):
        self.assertLessEqual(mailer.MAX_PER_RUN, 100)


if __name__ == "__main__":
    unittest.main()
