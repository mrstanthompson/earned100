"""Checks for the money first aid page.

Run with:  python -m unittest discover tests
"""

import pathlib
import re
import unittest

from app import pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()

TRUSTED_HOSTS = {
    "211.org", "nfcc.org", "www.usa.gov", "www.consumerfinance.gov",
    "reportfraud.ftc.gov", "988lifeline.org",
}


class FirstAidTests(unittest.TestCase):

    def setUp(self):
        self.html = pages.first_aid_page()

    def test_route_serves_the_page(self):
        self.assertIn('@app.get("/first-aid", response_class=HTMLResponse)', MAIN)
        self.assertIn("return pages.first_aid_page()", MAIN)

    def test_covers_each_hard_moment(self):
        for slug in ("job", "bill", "behind", "scam"):
            self.assertIn(f'id="{slug}"', self.html)
            self.assertIn(f'href="#{slug}"', self.html)

    def test_outside_links_go_only_to_trusted_free_help(self):
        hosts = set(re.findall(r'href="https://([^/"]+)', self.html))
        hosts -= {"fonts.googleapis.com", "fonts.gstatic.com"}
        self.assertTrue(hosts)
        self.assertLessEqual(hosts, TRUSTED_HOSTS)
        self.assertNotIn('href="http://', self.html)

    def test_collects_nothing(self):
        for tag in ("<form", "<input", "<script"):
            self.assertNotIn(tag, self.html)
        self.assertIn("Nothing on this page is saved", self.html)

    def test_linked_from_footer_home_and_results(self):
        self.assertIn('href="/first-aid"', pages.home_page())
        self.assertIn('<a href="/first-aid">Money first aid</a>', pages.community_rules_page())
        result = {"score": 40, "level": "Steadying", "level_meaning": "x",
                  "categories": [], "next_moves": []}
        self.assertIn('href="/first-aid"', pages.results_page(result))


if __name__ == "__main__":
    unittest.main()
