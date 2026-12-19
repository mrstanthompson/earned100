"""Checks for the budget builder.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest

from app import calculators as calc, pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()


class BudgetRuleTests(unittest.TestCase):

    def test_guide_split(self):
        plan = calc.budget_plan(4000)
        self.assertEqual([r["guide_amount"] for r in plan["rows"]], [2000, 1200, 800])
        self.assertFalse(plan["compared"])
        self.assertEqual(sum(r["guide_percent"] for r in plan["rows"]), 100)

    def test_compare(self):
        plan = calc.budget_plan(4000, 2400, 1300, 200)
        self.assertTrue(plan["compared"])
        self.assertEqual([r["actual_percent"] for r in plan["rows"]], [60, 32, 5])
        self.assertEqual(plan["left_over"], 100)
        text = " ".join(plan["notes"])
        self.assertIn("$100 a month without a job", text)
        self.assertIn("more than half", text)
        self.assertIn("above 30%", text)

    def test_overspending(self):
        plan = calc.budget_plan(3000, 2500, 800)
        self.assertEqual(plan["left_over"], -300)
        self.assertIn("$300 more than your take-home pay", plan["notes"][0])

    def test_strong_saver(self):
        plan = calc.budget_plan(5000, 2000, 1000, 1500)
        self.assertIn("strong habit", " ".join(plan["notes"]))

    def test_notes_are_warm(self):
        for args in ((4000, 2400, 1300, 200), (3000, 2500, 800), (5000, 2000, 1000, 1500)):
            text = " ".join(calc.budget_plan(*args)["notes"]).lower()
            for word in ("you must", "you should", "bad", "failed"):
                self.assertNotIn(word, text)


class BudgetPageTests(unittest.TestCase):

    def test_form_and_result(self):
        form = pages.budget_page()
        self.assertIn('action="/calculators/budget"', form)
        self.assertIn("Nothing you enter is saved", form)
        html = pages.budget_page({"take_home": "4000"}, calc.budget_plan(4000, 2400, 1300, 200))
        self.assertIn("$2,000", html)
        self.assertIn("How your spending compares", html)

    def test_escapes(self):
        self.assertNotIn("<script>", pages.budget_page({"take_home": "<script>"}, error="x"))

    def test_linked_from_calculators_and_home(self):
        self.assertIn('href="/calculators/budget"', pages.calculators_page())
        self.assertIn('href="/calculators/budget"', pages.home_page())

    def test_route_saves_nothing(self):
        tree = ast.parse(MAIN)
        fn = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "budget_result")
        self.assertNotIn("SessionLocal", ast.unparse(fn))


if __name__ == "__main__":
    unittest.main()
