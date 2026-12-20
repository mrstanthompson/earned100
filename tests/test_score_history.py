"""Checks for saved score history.

Run with:  python -m unittest discover tests
"""

import ast
import json
import pathlib
import unittest

from app import history, pages
from app.scoring import CATEGORIES, score_answers

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
TREE = ast.parse(MAIN)


def fn_source(name):
    return ast.unparse(next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name))


ANSWERS = {cat.field: cat.choices[1].key for cat in CATEGORIES}
RESULT = score_answers(ANSWERS)
SCORES = [
    {"id": 3, "saved_on": "2026-12-19", "score": 48, "level": "Steadying", "parts": history.parts_json(RESULT)},
    {"id": 2, "saved_on": "2026-11-18", "score": 41, "level": "Steadying", "parts": "{}"},
    {"id": 1, "saved_on": "2026-10-15", "score": 41, "level": "Steadying", "parts": "{}"},
]


class HistoryRuleTests(unittest.TestCase):

    def test_parts_keep_points_not_answers(self):
        parts = json.loads(history.parts_json(RESULT))
        self.assertEqual(set(parts), {c.name for c in CATEGORIES})
        for answer in ANSWERS.values():
            self.assertNotIn(answer, history.parts_json(RESULT))
        self.assertEqual(history.parts_from_json("not json"), {})

    def test_change_text(self):
        self.assertIn("first score", history.change_text([]))
        self.assertIn("starting point", history.change_text(SCORES[:1]))
        self.assertIn("Up 7 points", history.change_text(SCORES))
        self.assertIn("Holding steady", history.change_text(SCORES[1:]))
        self.assertIn("fresh start", history.change_text([SCORES[1], SCORES[0]]))

    def test_chart(self):
        self.assertEqual(history.chart_svg(SCORES[:1]), "")
        svg = history.chart_svg(SCORES)
        self.assertTrue(svg.startswith("<svg"))
        self.assertEqual(svg.count("<circle"), 3)
        self.assertIn("Oct 15", svg)


class HistoryPageTests(unittest.TestCase):

    def test_results_save_box(self):
        member = pages.results_page(RESULT, save="member", answers=ANSWERS)
        self.assertIn('action="/scores/save"', member)
        for field, key in ANSWERS.items():
            self.assertIn(f'name="{field}" value="{key}"', member)
        guest = pages.results_page(RESULT, save="guest", answers=ANSWERS)
        self.assertIn('href="/signin"', guest)
        self.assertNotIn("/scores/save", guest)
        self.assertNotIn("/scores/save", pages.results_page(RESULT))

    def test_progress_page(self):
        html = pages.scores_page(SCORES)
        self.assertIn("<svg", html)
        self.assertIn('action="/scores/3/delete"', html)
        self.assertIn('action="/scores/delete-all"', html)
        self.assertIn("Your latest score by area", html)
        self.assertIn("haven't saved a score", pages.scores_page([]))

    def test_account_tile(self):
        self.assertIn("See my progress", pages.account_page("a@b.com", [], scores=SCORES))
        self.assertIn("save your score", pages.account_page("a@b.com", [], scores=[]))

    def test_privacy(self):
        self.assertIn("We never save your answers", pages.privacy_page())


class HistoryRouteTests(unittest.TestCase):

    def test_score_is_recalculated_on_the_server(self):
        src = fn_source("score_save")
        self.assertIn("score_answers(answers)", src)
        self.assertIn("history.parts_json(result)", src)

    def test_routes_need_a_member_and_use_their_own_id(self):
        for name in ("score_save", "scores_history", "score_delete", "score_delete_all"):
            self.assertIn("current_member_record", fn_source(name), name)
        for name in ("score_save", "score_delete", "score_delete_all"):
            self.assertIn("SavedScore.user_id == member[0]", fn_source(name), name)
        self.assertIn("_my_scores(db, member[0])", fn_source("scores_history"))

    def test_table_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.saved_score import"),
                        MAIN.index("\ncreate_missing_tables()\n"))


if __name__ == "__main__":
    unittest.main()
