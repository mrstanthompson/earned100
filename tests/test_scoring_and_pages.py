"""Tests for the Earned100 score and public pages.

Run with:  python -m unittest discover tests
No database or web server needed.
"""

import re
import unittest

from app.pages import assessment_page, home_page, privacy_page, results_page
from app.scoring import CATEGORIES, score_answers

BEST = {c.field: max(c.choices, key=lambda ch: ch.points).key for c in CATEGORIES}
WORST = {c.field: min(c.choices, key=lambda ch: ch.points).key for c in CATEGORIES}


class ScoringTests(unittest.TestCase):

    def test_weights_add_up_to_100(self):
        self.assertEqual(sum(c.max_points for c in CATEGORIES), 100)

    def test_top_choice_in_each_category_earns_full_points(self):
        for c in CATEGORIES:
            self.assertEqual(max(ch.points for ch in c.choices), c.max_points, c.name)

    def test_best_answers_score_100(self):
        result = score_answers(BEST)
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["level"], "Wealth Builder")
        self.assertEqual(result["next_moves"], [])

    def test_worst_answers_score_low_and_get_three_moves(self):
        result = score_answers(WORST)
        self.assertLess(result["score"], 25)
        self.assertEqual(result["level"], "Financially Vulnerable")
        self.assertEqual(len(result["next_moves"]), 3)

    def test_debt_free_scores_higher_than_growing_debt(self):
        # The old form sent "Debt free", which the old scorer didn't recognize,
        # so debt-free visitors got 0 points for debt.
        free = score_answers(dict(BEST, debt_health="free"))["score"]
        growing = score_answers(dict(BEST, debt_health="growing"))["score"]
        self.assertGreater(free, growing)

    def test_every_choice_is_scored_and_ladders_go_up(self):
        for c in CATEGORIES:
            for ch in c.choices:
                result = score_answers(dict(BEST, **{c.field: ch.key}))
                self.assertGreaterEqual(result["score"], 0)
                if ch.points < c.max_points:
                    self.assertTrue(ch.next_step, f"{c.name}/{ch.key} needs a next step")

    def test_next_moves_are_ranked_by_points(self):
        answers = dict(BEST, savings="500_to_1m", savings_rate="6_10", budgeting="sometimes")
        moves = score_answers(answers)["next_moves"]
        pts = [m["points_available"] for m in moves]
        self.assertEqual(pts, sorted(pts, reverse=True))
        self.assertEqual(moves[0]["category"], "Safety")

    def test_level_thresholds(self):
        mid = score_answers(dict(WORST, savings="6m_plus", savings_rate="20_plus", debt_health="free"))
        self.assertEqual(mid["score"], 67)
        self.assertEqual(mid["level"], "Momentum")

    def test_unknown_or_missing_answer_is_rejected(self):
        with self.assertRaises(ValueError):
            score_answers(dict(BEST, savings="lots"))
        missing = dict(BEST)
        del missing["investing"]
        with self.assertRaises(ValueError):
            score_answers(missing)


class PageTests(unittest.TestCase):

    def test_form_values_match_scoring_keys(self):
        html = assessment_page()
        for c in CATEGORIES:
            values = re.findall(rf'name="{c.field}" value="([^"]+)"', html)
            self.assertEqual(values, [ch.key for ch in c.choices])

    def test_results_page_shows_score_and_moves(self):
        result = score_answers(WORST)
        html = results_page(result)
        self.assertIn(f"<strong>{result['score']}</strong>", html)
        self.assertIn("Your next points", html)
        self.assertNotIn("/dashboard/", html)

    def test_error_keeps_previous_answers(self):
        html = assessment_page(error="Please answer every question", previous={"savings": "3_to_5m"})
        self.assertIn('value="3_to_5m" required checked', html)
        self.assertIn("Please answer every question", html)

    def test_pages_render_with_disclaimer(self):
        for html in (home_page(), privacy_page(), assessment_page()):
            self.assertIn("not financial, tax or legal advice", html)
            self.assertTrue(html.startswith("<!DOCTYPE html>"))


if __name__ == "__main__":
    unittest.main()


class ContactTests(unittest.TestCase):

    def test_contact_email_on_every_page_and_privacy(self):
        from app.pages import CONTACT_EMAIL
        self.assertEqual(CONTACT_EMAIL, "hello@earned100.com")
        for html in (home_page(), assessment_page(), privacy_page()):
            self.assertIn('href="mailto:hello@earned100.com"', html)
        self.assertIn("write to <a href=\"mailto:hello@earned100.com\"", privacy_page())
        self.assertNotIn("{CONTACT_EMAIL}", privacy_page())
