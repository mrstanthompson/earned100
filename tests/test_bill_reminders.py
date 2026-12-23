"""Tests for Plus bill reminder emails and the Plus switch.

Run with:  python -m unittest discover tests
"""

import unittest
from datetime import date

from app import bill_reminders as br
from app import pages, plus

TODAY = date(2027, 1, 12)   # a Tuesday


def bill(id, name, day, cents=0, autopay=0, paid=""):
    return {"id": id, "name": name, "due_day": day, "amount_cents": cents,
            "autopay": autopay, "paid_month": paid}


class PlusSwitchTests(unittest.TestCase):
    def test_off_by_default(self):
        self.assertEqual(plus.mode(""), plus.OFF)
        self.assertEqual(plus.mode("yes"), plus.OFF)
        self.assertEqual(plus.mode(" Test "), plus.TEST)
        self.assertFalse(plus.has_plus({"status": "active", "ends_at": 0}, 100, setting=""))
        self.assertFalse(plus.has_plus(None, 100, is_owner=True, setting="off"))

    def test_owner_and_active_plans(self):
        self.assertTrue(plus.has_plus(None, 100, is_owner=True, setting="test"))
        self.assertTrue(plus.has_plus({"status": "active", "ends_at": 0}, 100, setting="on"))
        self.assertTrue(plus.has_plus({"status": "active", "ends_at": 200}, 100, setting="on"))
        self.assertFalse(plus.has_plus({"status": "active", "ends_at": 50}, 100, setting="on"))
        self.assertFalse(plus.has_plus({"status": "cancelled", "ends_at": 0}, 100, setting="on"))
        self.assertFalse(plus.has_plus(None, 100, setting="on"))

    def test_note_only_when_on(self):
        self.assertTrue(plus.show_plus_note("on"))
        self.assertFalse(plus.show_plus_note("test"))
        self.assertFalse(plus.show_plus_note(""))


class DueSoonTests(unittest.TestCase):
    def test_window(self):
        self.assertEqual(br.due_soon(bill(1, "Rent", 15), TODAY, 3), date(2027, 1, 15))
        self.assertEqual(br.due_soon(bill(1, "Rent", 12), TODAY, 3), TODAY)
        self.assertIsNone(br.due_soon(bill(1, "Rent", 16), TODAY, 3))
        self.assertEqual(br.due_soon(bill(1, "Rent", 16), TODAY, 5), date(2027, 1, 16))

    def test_skips_paid_and_late(self):
        self.assertIsNone(br.due_soon(bill(1, "Rent", 14, paid="2027-01"), TODAY, 3))
        self.assertIsNone(br.due_soon(bill(1, "Rent", 10), TODAY, 3))

    def test_next_month_window(self):
        jan30 = date(2027, 1, 30)
        self.assertEqual(br.due_soon(bill(1, "Phone", 1, paid="2027-01"), jan30, 3), None)
        # Unpaid bill due on the 31st in a short month falls on the last day.
        feb26 = date(2027, 2, 26)
        self.assertEqual(br.due_soon(bill(1, "Card", 31), feb26, 3), date(2027, 2, 28))

    def test_once_per_due_date(self):
        bills = [bill(1, "Rent", 14), bill(2, "Phone", 13), bill(3, "Gym", 25)]
        pairs = br.bills_to_remind(bills, TODAY, 3, {(1, "2027-01-14")})
        self.assertEqual([b["name"] for b, _ in pairs], ["Phone"])
        pairs = br.bills_to_remind(bills, TODAY, 3, set())
        self.assertEqual([b["name"] for b, _ in pairs], ["Phone", "Rent"])

    def test_clean_days(self):
        self.assertEqual(br.clean_days("5"), 5)
        self.assertEqual(br.clean_days("4"), br.DEFAULT_DAYS)
        self.assertEqual(br.clean_days("x"), br.DEFAULT_DAYS)


class EmailTests(unittest.TestCase):
    def test_one_bill(self):
        msg = br.build_email([(bill(1, "Rent", 15, 120000), date(2027, 1, 15))], TODAY)
        self.assertEqual(msg["subject"], "Rent is due Friday")
        self.assertIn("Rent ($1,200", msg["text"])
        self.assertIn("Friday, January 15", msg["text"])
        self.assertIn("https://earned100.com/my-bills", msg["text"])
        self.assertIn("turn them off", msg["text"])

    def test_several_and_autopay(self):
        pairs = [(bill(2, "Phone", 12, autopay=1), TODAY), (bill(1, "Car", 13, 30000), date(2027, 1, 13))]
        msg = br.build_email(pairs, TODAY)
        self.assertEqual(msg["subject"], "2 bills are due soon")
        self.assertIn("Phone (amount varies) is due today", msg["text"])
        self.assertIn("make sure the money is there", msg["text"])
        self.assertIn("tomorrow, Wednesday", msg["text"])

    def test_html_escapes_names(self):
        msg = br.build_email([(bill(1, "<b>Rent</b>", 12), TODAY)], TODAY)
        self.assertNotIn("<b>Rent</b>", msg["html"])
        self.assertIn("&lt;b&gt;Rent", msg["html"])


class BillsPageTests(unittest.TestCase):
    def test_hidden_when_off(self):
        html = pages.bills_page([], TODAY, reminders=None)
        self.assertNotIn("Plus", html)
        self.assertNotIn("/my-bills/reminders", html)

    def test_note_for_members_without_plus(self):
        html = pages.bills_page([], TODAY, reminders={"plus": False})
        self.assertIn("Plus is coming soon", html)
        self.assertNotIn("/my-bills/reminders", html)

    def test_setting_for_plus_members(self):
        html = pages.bills_page([], TODAY, reminders={"plus": True, "enabled": False, "days": 3})
        self.assertIn('action="/my-bills/reminders"', html)
        self.assertIn("Turn reminders on", html)
        self.assertIn('name="enabled" value="1"', html)
        html = pages.bills_page([], TODAY, reminders={"plus": True, "enabled": True, "days": 5})
        self.assertIn("Turn reminders off", html)
        self.assertIn('<option value="5" selected>', html)


if __name__ == "__main__":
    unittest.main()
