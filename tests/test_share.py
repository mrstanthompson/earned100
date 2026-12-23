"""Tests for the shareable score card.

Run with:  python -m unittest discover tests
"""

import pathlib
import re
import unittest

from app import pages, share
from app.scoring import score_answers

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ShareTests(unittest.TestCase):
    def test_clean_score(self):
        self.assertEqual(share.clean_score("72"), 72)
        self.assertEqual(share.clean_score(" 0 "), 0)
        self.assertIsNone(share.clean_score("101"))
        self.assertIsNone(share.clean_score("-1"))
        self.assertIsNone(share.clean_score("<script>"))
        self.assertIsNone(share.clean_score(""))

    def test_card_level_comes_from_score(self):
        self.assertEqual(share.card(80)["level"], "Thriving")
        self.assertEqual(share.card(10)["level"], "Starting")
        self.assertEqual(share.card(50)["step"], 2)
        self.assertEqual(share.card(72)["url"], "https://earned100.com/card?score=72")
        self.assertEqual(share.card(72)["image"], "https://earned100.com/og/building.png")

    def test_images_exist_for_every_level(self):
        for name in share.LEVEL_NAMES:
            path = ROOT / "app" / "static" / "og" / f"{name.lower()}.png"
            self.assertTrue(path.exists(), path)
            self.assertEqual(path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


class CardPageTests(unittest.TestCase):
    def test_page_has_preview_tags_and_no_personal_data(self):
        html = pages.card_page(share.card(64))
        self.assertIn('<meta property="og:image" content="https://earned100.com/og/building.png">', html)
        self.assertIn('summary_large_image', html)
        self.assertIn("Earned100 score: 64", html)
        self.assertIn('href="/assessment"', html)
        self.assertNotIn("@", re.search(r'id="card-data">(.*?)</script>', html).group(1))

    def test_data_block_cannot_break_out(self):
        html = pages.card_page(share.card(64))
        data = re.search(r'id="card-data">(.*?)</script>', html, re.S).group(1)
        self.assertNotIn("<", data)

    def test_results_page_links_to_card(self):
        from app.scoring import CATEGORIES
        result = score_answers({c.field: c.choices[1].key for c in CATEGORIES})
        html = pages.results_page(result)
        self.assertIn(f'href="/card?score={result["score"]}"', html)


if __name__ == "__main__":
    unittest.main()
