"""Savings goals: the rules that can be tested without a database.

Members set a goal (a name, a target amount and an optional date) and log
what they put toward it. Goals are private to the member.
"""

from datetime import date

from app.calculators import parse_money

KINDS = {
    "emergency_fund": "Emergency fund",
    "debt_payoff": "Pay off a debt",
    "savings": "Save for something",
    "investing": "Start investing",
}
MAX_NAME = 60
MAX_ACTIVE = 5
MAX_TARGET = 10_000_000


def clean_goal(kind, name, target, target_date, today):
    """Return (goal, error). Amounts are stored in whole cents."""
    name = " ".join((name or "").split())
    if kind not in KINDS:
        return None, "Please pick what kind of goal this is."
    if not name:
        name = KINDS[kind]
    if len(name) > MAX_NAME:
        return None, f"Please keep the goal name under {MAX_NAME} characters."
    try:
        amount = parse_money(target, "a target amount", allow_zero=False, maximum=MAX_TARGET)
    except ValueError as exc:
        return None, str(exc)
    when = ""
    if (target_date or "").strip():
        try:
            when_date = date.fromisoformat(target_date.strip())
        except ValueError:
            return None, "Please pick a target date from the calendar, or leave it blank."
        if when_date <= today:
            return None, "Please pick a target date in the future, or leave it blank."
        if (when_date - today).days > 365 * 40:
            return None, "Please pick a target date within the next 40 years."
        when = when_date.isoformat()
    return {"kind": kind, "name": name, "target_cents": to_cents(amount), "target_date": when}, None


def clean_amount(text):
    """An amount added to a goal. A minus sign takes money back out."""
    raw = (text or "").strip()
    negative = raw.startswith("-")
    try:
        amount = parse_money(raw.lstrip("-"), "an amount", allow_zero=False, maximum=MAX_TARGET)
    except ValueError as exc:
        return None, str(exc)
    cents = to_cents(amount)
    return (-cents if negative else cents), None


def to_cents(amount):
    return int(round(amount * 100))


def dollars(cents):
    value = cents / 100
    return f"${value:,.0f}" if value == int(value) else f"${value:,.2f}"


def percent(saved_cents, target_cents):
    if target_cents <= 0:
        return 0
    return max(0, min(100, round(100 * saved_cents / target_cents)))


def months_between(today, target_date):
    """Whole months left until the target date, at least 1."""
    months = (target_date.year - today.year) * 12 + (target_date.month - today.month)
    if target_date.day < today.day:
        months -= 1
    return max(1, months)


def plan_line(goal, today):
    """A warm line about where the goal stands and, with a date, what it takes."""
    remaining = goal["target_cents"] - goal["saved_cents"]
    if remaining <= 0:
        return "You reached this goal. That took real, steady work. Well done!"
    left = f"{dollars(remaining)} to go."
    if not goal.get("target_date"):
        return left
    when = date.fromisoformat(goal["target_date"])
    if when <= today:
        return f"{left} The target date has passed. You can set a new one whenever you're ready."
    months = months_between(today, when)
    per_month = -(-remaining // months)   # round up to the cent
    return (f"{left} About {dollars(per_month)} a month gets you there by "
            f"{when.strftime('%B %Y')}.")
