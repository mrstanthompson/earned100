"""Checks for the shield logo and the browser tab icon.

Run with:  python -m unittest discover tests
"""

import pathlib
import unittest
import xml.etree.ElementTree as ET

from app import pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()


class LogoTests(unittest.TestCase):

    def test_favicon_is_valid_svg_with_four_ribbons(self):
        root = ET.fromstring(pages.FAVICON_SVG)
        self.assertTrue(root.tag.endswith("svg"))
        colors = [el.get("fill") for el in root.iter() if el.tag.endswith("path")]
        for ribbon in ("#B9D8C3", "#7FB394", "#E3A83B", "#A86A12"):
            self.assertIn(ribbon, colors)

    def test_header_uses_the_shield_and_links_the_icon(self):
        html = pages.home_page()
        self.assertIn('viewBox="0 0 120 150"', html)
        self.assertIn('rel="icon" type="image/svg+xml" href="/favicon.svg"', html)

    def test_icon_routes(self):
        self.assertIn('@app.get("/favicon.svg")', MAIN)
        self.assertIn('media_type="image/svg+xml"', MAIN)


if __name__ == "__main__":
    unittest.main()
