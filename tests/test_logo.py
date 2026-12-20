"""Checks for the Key 100 logo and the browser tab icon.

Run with:  python -m unittest discover tests
"""

import pathlib
import unittest
import xml.etree.ElementTree as ET

from app import pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()


class LogoTests(unittest.TestCase):

    def test_favicon_is_a_key_with_two_zeros_and_four_teeth(self):
        root = ET.fromstring(pages.FAVICON_SVG)
        self.assertTrue(root.tag.endswith("svg"))
        rings = [el for el in root.iter() if el.tag.endswith("circle")]
        teeth = [el for el in root.iter() if el.tag.endswith("rect")]
        self.assertEqual(len(rings), 2)
        self.assertEqual(len(teeth), 4)
        heights = [int(el.get("height")) for el in teeth]
        self.assertEqual(heights, sorted(heights))

    def test_header_uses_the_shield_and_links_the_icon(self):
        html = pages.home_page()
        self.assertIn('<svg width="80" height="40" viewBox="6 26 108 54"', html)
        self.assertIn('rel="icon" type="image/svg+xml" href="/favicon.svg"', html)

    def test_icon_routes(self):
        self.assertIn('@app.get("/favicon.svg")', MAIN)
        self.assertIn('media_type="image/svg+xml"', MAIN)


if __name__ == "__main__":
    unittest.main()
