"""Bill due-date tracker: the rules that can be tested without a database.

Members list their monthly bills with the day each is due. Each month
they can mark a bill paid. Bills are private to the member, and the
tracker never asks for account numbers.
"""

import calendar
import re
from datetime import date

from app.calculators import parse_money
from app.goals import dollars, to_cents

MAX_NAME = 40
MAX_BILLS = 30
MAX_AMOUNT = 1_000_000
SOON_DAYS = 7

# A long run of digits looks like an account or card number.
_LONG_NUMBER = re.compile(r"\d[\d\s-]{5,}\d")


def clean_bill(name, amount, due_day, autopay):
    """Return (bill, error). Amount is optional; blank means it varies."""
    name = " ".join((name or "").split())
    if not name:
        return None, "Please give the bill a name, like Rent or Phone."
    if len(name) > MAX_NAME:
        return None, f"Please keep the bill name under {MAX_NAME} characters."
    if _LONG_NUMBER.search(name):
        return None, "Please leave account numbers out. A name like Electric is all you need."
    try:
        day = int(str(due_day).strip())
    except ValueError:
        return None, "Please pick the day of the month the bill is due."
    if not 1 <= day <= 31:
        return None, "Please pick a due day from 1 to 31."
    cents = 0
    if (amount or "").strip():
        try:
            cents = to_cents(parse_money(amount, "an amount", allow_zero=False, maximum=MAX_AMOUNT))
        except ValueError as exc:
            return None, str(exc)
    return {"name": name, "amount_cents": cents, "due_day": day,
            "autopay": 1 if autopay else 0}, None


def due_in_month(due_day, year, month):
    """The due date in a given month. A bill due on the 31st is due on the
    last day of shorter months."""
    return date(year, month, min(due_day, calendar.monthrange(year, month)[1]))


def month_key(day):
    return f"{day.year:04d}-{day.month:02d}"


def _next_month(day):
    return (day.year + 1, 1) if day.month == 12 else (day.year, day.month + 1)


def status(bill, today):
    """Where a bill stands this month.

    Returns a dict with state ("paid", "late", "today", "soon" or "later"),
    the next due date, and the number of days until it (negative if late).
    """
    this_due = due_in_month(bill["due_day"], today.year, today.month)
    if bill.get("paid_month") == month_key(today):
        nxt = due_in_month(bill["due_day"], *_next_month(today))
        return {"state": "paid", "due": nxt, "days": (nxt - today).days}
    days = (this_due - today).days
    if days < 0:
        state = "late"
    elif days == 0:
        state = "today"
    elif days <= SOON_DAYS:
        state = "soon"
    else:
        state = "later"
    return {"state": state, "due": this_due, "days": days}


def status_line(bill, today):
    s = status(bill, today)
    when = f'{s["due"]:%B} {s["due"].day}'
    if s["state"] == "paid":
        return f"Paid this month. Next due {when}."
    if s["state"] == "late":
        n = -s["days"]
        auto = (" It's on autopay, so check that it went through." if bill.get("autopay")
                else " Already paid? Mark it paid.")
        return f"Was due {when}, {n} day{'s' if n != 1 else ''} ago.{auto}"
    if s["state"] == "today":
        return "Due today."
    n = s["days"]
    return f"Due {when}, in {n} day{'s' if n != 1 else ''}."


def sort_bills(bills, today):
    """Late first, then by how soon each is due; paid bills last."""
    order = {"late": 0, "today": 1, "soon": 2, "later": 3, "paid": 4}

    def key(b):
        s = status(b, today)
        return (order[s["state"]], s["days"], b["name"].lower())
    return sorted(bills, key=key)


def summary(bills, today):
    """Totals for the month: what's known, what's paid, what's left."""
    total = sum(b["amount_cents"] for b in bills)
    paid = sum(b["amount_cents"] for b in bills if status(b, today)["state"] == "paid")
    late = sum(1 for b in bills if status(b, today)["state"] == "late")
    soon = sum(1 for b in bills if status(b, today)["state"] in ("today", "soon"))
    varies = sum(1 for b in bills if not b["amount_cents"])
    return {"total": total, "paid": paid, "left": total - paid, "late": late, "soon": soon,
            "varies": varies, "count": len(bills)}


__all__ = ["clean_bill", "due_in_month", "month_key", "status", "status_line",
           "sort_bills", "summary", "dollars", "MAX_BILLS", "MAX_NAME"]
