"""Tests for the free calculators (math and pages)."""

import unittest

from app import calculators as calc
from app import pages


class ParseTests(unittest.TestCase):

    def test_money_accepts_common_formats(self):
        self.assertEqual(calc.parse_money("$1,250.50", "x"), 1250.5)
        self.assertEqual(calc.parse_money(" 0 ", "x"), 0)

    def test_money_rejects_bad_input(self):
        for bad in ["", "abc", "-5"]:
            with self.assertRaises(ValueError):
                calc.parse_money(bad, "x")
        with self.assertRaises(ValueError):
            calc.parse_money("0", "x", allow_zero=False)

    def test_rate(self):
        self.assertEqual(calc.parse_rate("22.9%", "x"), 22.9)
        with self.assertRaises(ValueError):
            calc.parse_rate("150", "x")


class EmergencyFundTests(unittest.TestCase):

    def test_goal_gap_and_time(self):
        r = calc.emergency_fund(3000, 4500, 500, 6)
        self.assertEqual(r["target"], 18000)
        self.assertEqual(r["gap"], 13500)
        self.assertEqual(r["months_covered_now"], 1.5)
        self.assertEqual(r["months_to_goal"], 27)
        self.assertEqual(r["progress_percent"], 25)
        self.assertEqual([m["months_away"] for m in r["milestones"]], [0, 9, 27])

    def test_already_there_and_no_saving(self):
        self.assertEqual(calc.emergency_fund(1000, 7000, 0, 6)["months_to_goal"], 0)
        self.assertIsNone(calc.emergency_fund(1000, 0, 0, 3)["months_to_goal"])


class DebtPayoffTests(unittest.TestCase):

    def test_zero_interest_single_debt(self):
        p = calc.payoff_plan([calc.Debt("Card", 1000, 0, 100)], 0, "avalanche")
        self.assertEqual(p["months"], 10)
        self.assertEqual(p["total_interest"], 0)

    def test_avalanche_never_costs_more_than_snowball(self):
        debts = [calc.Debt("Store card", 800, 26.99, 30),
                 calc.Debt("Visa", 6000, 22.9, 150),
                 calc.Debt("Car", 9000, 6.5, 250)]
        r = calc.compare_methods(debts, 200)
        a, s = r["avalanche"], r["snowball"]
        self.assertLessEqual(a["total_interest"], s["total_interest"])
        self.assertEqual(a["order"][0], "Store card")   # highest rate
        self.assertEqual(s["order"][0], "Store card")   # smallest balance
        self.assertLess(a["total_interest"], r["minimums_only"]["total_interest"])
        self.assertEqual(set(a["paid_off"]), {"Store card", "Visa", "Car"})

    def test_payment_smaller_than_interest_never_ends(self):
        p = calc.payoff_plan([calc.Debt("Card", 10000, 30, 50)], 0, "avalanche")
        self.assertIsNone(p["months"])


class CalculatorPageTests(unittest.TestCase):

    def test_pages_render_and_link_to_assessment(self):
        r = calc.emergency_fund(3000, 4500, 500, 6)
        debts = [calc.Debt("Visa", 6000, 22.9, 150)]
        for html in (pages.calculators_page(), pages.emergency_fund_page(),
                     pages.emergency_fund_page({"monthly_essentials": "3000"}, r),
                     pages.debt_payoff_page(),
                     pages.debt_payoff_page({}, calc.compare_methods(debts, 100))):
            self.assertIn('href="/assessment"', html)
            self.assertIn("not personalized investment, tax or legal advice", html)
        self.assertIn("$18,000", pages.emergency_fund_page({}, r))

    def test_user_text_is_escaped(self):
        html = pages.debt_payoff_page({"name1": "<script>x</script>"}, error="<b>bad</b>")
        self.assertNotIn("<script>x</script>", html)
        self.assertNotIn("<b>bad</b>", html)

    def test_menu_and_home_link_to_calculators(self):
        self.assertIn('href="/calculators"', pages.home_page())
        self.assertIn('href="/calculators/debt-payoff"', pages.home_page())


if __name__ == "__main__":
    unittest.main()
