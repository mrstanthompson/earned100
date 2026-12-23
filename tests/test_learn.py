"""Checks for the Learn library, the sitemap and robots.txt.

Run with:  python -m unittest discover tests
"""

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET

from app import learn, pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
SITE = "https://earned100.com"
TRUSTED_HOSTS = {"www.annualcreditreport.com", "consumer.ftc.gov", "www.identitytheft.gov",
                 "reportfraud.ftc.gov", "www.consumerfinance.gov", "www.fdic.gov", "www.irs.gov",
                 "fonts.googleapis.com", "fonts.gstatic.com"}


class GuideDataTests(unittest.TestCase):

    def test_guides_are_complete_and_unique(self):
        slugs = [g["slug"] for g in learn.GUIDES]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertGreaterEqual(len(slugs), 16)
        for g in learn.GUIDES:
            self.assertRegex(g["slug"], r"^[a-z0-9-]+$")
            self.assertIn(g["topic"], learn.TOPICS)
            self.assertTrue(g["title"] and g["summary"] and g["body"])
            self.assertLessEqual(len(g["summary"]), 200, g["slug"])
            kinds = {k for k, _ in g["body"]}
            self.assertLessEqual(kinds, {"p", "h2", "ul", "ol", "tool"})
            self.assertIn("tool", kinds, f"{g['slug']} should end with a tool to try")

    def test_guides_hold_no_html(self):
        for g in learn.GUIDES:
            for kind, value in g["body"]:
                texts = value if isinstance(value, (list, tuple)) else [value]
                for t in texts:
                    self.assertNotIn("<", str(t), g["slug"])

    def test_find_and_related(self):
        g = learn.find("credit-freeze")
        self.assertEqual(g["topic"], "Protection")
        self.assertIsNone(learn.find("nope"))
        rel = learn.related(g)
        self.assertEqual(len(rel), 2)
        self.assertNotIn(g, rel)
        self.assertEqual(rel[0]["topic"], "Protection")


class LearnPageTests(unittest.TestCase):

    def test_index_lists_every_guide(self):
        html = pages.learn_index_page()
        for g in learn.GUIDES:
            self.assertIn(f'href="/learn/{g["slug"]}"', html)

    def test_guide_page_has_title_description_and_not_advice_note(self):
        g = learn.find("snowball-vs-avalanche")
        html = pages.learn_guide_page(g)
        self.assertIn(f"<title>{g['title']} | Earned100</title>", html)
        self.assertIn('content="Two proven ways', html)
        self.assertIn("not personalized advice", html)
        self.assertIn('href="/calculators/debt-payoff"', html)

    def test_outside_links_go_only_to_official_sites(self):
        for g in learn.GUIDES:
            hosts = set(re.findall(r'href="https://([^/"]+)', pages.learn_guide_page(g)))
            self.assertLessEqual(hosts, TRUSTED_HOSTS, g["slug"])

    def test_missing_guide_is_a_404(self):
        self.assertIn('status_code=404', MAIN)
        self.assertIn("Go to the Learn library", pages.learn_missing_page())

    def test_linked_from_nav_and_home(self):
        home = pages.home_page()
        self.assertIn('<a href="/learn">Learn</a>', home)
        self.assertIn('href="/learn/starter-emergency-fund"', home)


class SearchFileTests(unittest.TestCase):

    def test_sitemap_is_valid_xml_with_every_guide(self):
        root = ET.fromstring(pages.sitemap_xml(SITE))
        locs = [el.text for el in root.iter() if el.tag.endswith("loc")]
        self.assertIn(SITE + "/", locs)
        for g in learn.GUIDES:
            self.assertIn(f"{SITE}/learn/{g['slug']}", locs)
        for private in ("/account", "/my-bills", "/my-goals", "/wins/review"):
            self.assertNotIn(SITE + private, locs)

    def test_robots_points_to_sitemap_and_hides_member_pages(self):
        text = pages.robots_txt(SITE)
        self.assertIn("Sitemap: https://earned100.com/sitemap.xml", text)
        for private in ("/account", "/my-bills", "/my-goals", "/wins/review"):
            self.assertIn(f"Disallow: {private}", text)
        self.assertNotIn("Disallow: /learn", text)

    def test_routes(self):
        for path in ('"/learn"', '"/learn/{slug}"', '"/sitemap.xml"', '"/robots.txt"'):
            self.assertIn(f"@app.get({path}", MAIN)


if __name__ == "__main__":
    unittest.main()
