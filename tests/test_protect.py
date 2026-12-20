"""Checks for the protection checkup.

Run with:  python -m unittest discover tests
"""

import pathlib
import re
import unittest

from app import pages
from app.protect import ITEM_IDS, SECTIONS

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()

TRUSTED_HOSTS = {"www.annualcreditreport.com", "consumer.ftc.gov", "www.identitytheft.gov"}


class ProtectTests(unittest.TestCase):

    def setUp(self):
        self.html = pages.protect_page()

    def test_route_serves_the_page(self):
        self.assertIn('@app.get("/protect", response_class=HTMLResponse)', MAIN)
        self.assertIn("return pages.protect_page()", MAIN)

    def test_every_item_has_a_unique_id_and_a_tick(self):
        self.assertEqual(len(ITEM_IDS), len(set(ITEM_IDS)))
        for item_id in ITEM_IDS:
            self.assertIn(f'data-id="{item_id}"', self.html)
            self.assertIn(f'id="pc-{item_id}"', self.html)

    def test_covers_the_main_protections(self):
        titles = [t for t, _ in SECTIONS]
        self.assertEqual(titles, ["Your accounts", "Your credit", "Your safety net", "Your people", "Scam-proofing"])
        for word in ("two-step sign-in", "Freeze your credit", "beneficiaries", "insurance"):
            self.assertIn(word, self.html)

    def test_outside_links_go_only_to_official_sites(self):
        hosts = set(re.findall(r'href="https://([^/"]+)', self.html))
        hosts -= {"fonts.googleapis.com", "fonts.gstatic.com"}
        self.assertTrue(hosts)
        self.assertLessEqual(hosts, TRUSTED_HOSTS)

    def test_collects_nothing(self):
        self.assertNotIn("<form", self.html)
        self.assertNotIn('type="password"', self.html)
        self.assertNotIn("fetch(", self.html)
        self.assertIn("kept only in this browser", self.html)

    def test_linked_from_footer_home_and_first_aid(self):
        self.assertIn('href="/protect"', pages.home_page())
        self.assertIn('href="/protect"', pages.first_aid_page())
        self.assertIn('<a href="/protect">Protection checkup</a>', pages.community_rules_page())


if __name__ == "__main__":
    unittest.main()
