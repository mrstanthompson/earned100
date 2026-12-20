"""Checks for the bill due-date tracker.

Run with:  python -m unittest discover tests
"""

import ast
import pathlib
import unittest
from datetime import date

from app import bills, pages

MAIN = pathlib.Path(__file__).resolve().parents[1].joinpath("main.py").read_text()
TREE = ast.parse(MAIN)
TODAY = date(2026, 12, 20)


def fn_source(name):
    return ast.unparse(next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name))


RENT = {"id": 3, "name": "Rent", "amount_cents": 150000, "due_day": 1, "autopay": 0, "paid_month": ""}
PHONE = {"id": 4, "name": "Phone", "amount_cents": 8500, "due_day": 24, "autopay": 1, "paid_month": ""}
POWER = {"id": 5, "name": "Electric", "amount_cents": 0, "due_day": 31, "autopay": 0, "paid_month": ""}


class BillRuleTests(unittest.TestCase):

    def test_clean_bill(self):
        bill, error = bills.clean_bill("  Car   payment ", "$1,250.50", "15", True)
        self.assertIsNone(error)
        self.assertEqual(bill, {"name": "Car payment", "amount_cents": 125050, "due_day": 15, "autopay": 1})
        self.assertEqual(bills.clean_bill("Water", "", "3", False)[0]["amount_cents"], 0)

    def test_bad_bills(self):
        self.assertIsNotNone(bills.clean_bill("", "10", "1", False)[1])
        self.assertIsNotNone(bills.clean_bill("x" * 41, "10", "1", False)[1])
        self.assertIsNotNone(bills.clean_bill("Rent", "10", "0", False)[1])
        self.assertIsNotNone(bills.clean_bill("Rent", "10", "32", False)[1])
        self.assertIsNotNone(bills.clean_bill("Rent", "10", "soon", False)[1])
        self.assertIsNotNone(bills.clean_bill("Rent", "abc", "1", False)[1])

    def test_account_numbers_are_refused(self):
        for name in ("Card 4111 1111 1111 1111", "Acct 12345678", "Loan 123-456-789"):
            _, error = bills.clean_bill(name, "", "1", False)
            self.assertIn("account numbers", error)
        self.assertIsNone(bills.clean_bill("Visa 2026", "", "1", False)[1])

    def test_due_day_fits_short_months(self):
        self.assertEqual(bills.due_in_month(31, 2027, 2), date(2027, 2, 28))
        self.assertEqual(bills.due_in_month(31, 2028, 2), date(2028, 2, 29))
        self.assertEqual(bills.due_in_month(15, 2027, 2), date(2027, 2, 15))

    def test_status(self):
        self.assertEqual(bills.status(RENT, TODAY)["state"], "late")
        self.assertEqual(bills.status(PHONE, TODAY)["state"], "soon")
        self.assertEqual(bills.status(POWER, TODAY)["state"], "later")
        self.assertEqual(bills.status(dict(RENT, due_day=20), TODAY)["state"], "today")
        paid = bills.status(dict(RENT, paid_month="2026-12"), TODAY)
        self.assertEqual(paid["state"], "paid")
        self.assertEqual(paid["due"], date(2027, 1, 1))

    def test_last_month_paid_does_not_count_this_month(self):
        self.assertEqual(bills.status(dict(PHONE, paid_month="2026-11"), TODAY)["state"], "soon")

    def test_status_lines(self):
        self.assertIn("Already paid? Mark it paid.", bills.status_line(RENT, TODAY))
        self.assertIn("autopay", bills.status_line(dict(RENT, autopay=1), TODAY))
        self.assertEqual(bills.status_line(PHONE, TODAY), "Due December 24, in 4 days.")
        self.assertEqual(bills.status_line(dict(RENT, paid_month="2026-12"), TODAY),
                         "Paid this month. Next due January 1.")

    def test_sort_and_summary(self):
        order = [b["name"] for b in bills.sort_bills([POWER, dict(PHONE, paid_month="2026-12"), RENT], TODAY)]
        self.assertEqual(order, ["Rent", "Electric", "Phone"])
        s = bills.summary([RENT, dict(PHONE, paid_month="2026-12"), POWER], TODAY)
        self.assertEqual((s["total"], s["paid"], s["left"], s["late"], s["varies"]), (158500, 8500, 150000, 1, 1))


class BillPageTests(unittest.TestCase):

    def test_bills_page(self):
        html = pages.bills_page([RENT, PHONE, POWER], TODAY)
        self.assertIn('action="/my-bills/3/paid"', html)
        self.assertIn('action="/my-bills/3/delete"', html)
        self.assertIn("Past due", html)
        self.assertIn("Amount varies", html)
        self.assertIn("$1,585", html)
        self.assertIn("Never enter account numbers", html)

    def test_limit_hides_form(self):
        full = [dict(RENT, id=i) for i in range(bills.MAX_BILLS)]
        self.assertNotIn('action="/my-bills" method="post"', pages.bills_page(full, TODAY))
        self.assertIn('action="/my-bills" method="post"', pages.bills_page([], TODAY))

    def test_escapes(self):
        html = pages.bills_page([dict(RENT, name="<script>x</script>")], TODAY, values={"name": "<b>"})
        self.assertNotIn("<script>x", html)
        self.assertNotIn('value="<b>"', html)

    def test_account_tile_and_privacy(self):
        self.assertIn("See my bills", pages.account_page("a@b.com", [], bills=[RENT]))
        self.assertIn("Add my bills", pages.account_page("a@b.com", [], bills=[]))
        self.assertIn("<h2>Bills</h2>", pages.privacy_page())


class BillRouteTests(unittest.TestCase):

    def test_routes_need_a_member_and_use_their_own_id(self):
        for name in ("bills_home", "bill_create", "bill_paid", "bill_delete"):
            self.assertIn("current_member_record", fn_source(name), name)
        for name in ("bill_paid", "bill_delete"):
            self.assertIn("MemberBill.user_id == member[0]", fn_source(name), name)
        self.assertIn("user_id=member[0]", fn_source("bill_create"))

    def test_limit_checked_on_server(self):
        self.assertIn("member_bills.MAX_BILLS", fn_source("bill_create"))

    def test_table_registered_before_startup(self):
        self.assertLess(MAIN.index("from app.models.member_bill import"),
                        MAIN.index("\ncreate_missing_tables()\n"))


if __name__ == "__main__":
    unittest.main()
