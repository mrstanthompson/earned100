"""Math for the free calculators. No dependencies, no storage.

All amounts are in dollars. These are planning estimates for education,
not advice.
"""

from dataclasses import dataclass
from math import ceil

MAX_MONTHS = 600  # 50 years; beyond this we report "not paid off"


def parse_money(text, field, allow_zero=True, maximum=100_000_000):
    """Turn form text like "$1,250.50" into a float, or raise ValueError
    with a message a visitor can act on."""
    cleaned = (text or "").strip().replace(",", "").replace("$", "")
    if cleaned == "":
        raise ValueError(f"Please enter {field}.")
    try:
        value = float(cleaned)
    except ValueError:
        raise ValueError(f"Please enter {field} as a number.") from None
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError(f"Please enter {field} above zero.")
    if value > maximum:
        raise ValueError(f"Please check {field}; it looks too large.")
    return round(value, 2)


def parse_rate(text, field):
    """Interest rate as a percent, e.g. "22.9" or "22.9%"."""
    cleaned = (text or "").strip().replace("%", "")
    if cleaned == "":
        raise ValueError(f"Please enter {field}.")
    try:
        value = float(cleaned)
    except ValueError:
        raise ValueError(f"Please enter {field} as a number.") from None
    if not 0 <= value <= 100:
        raise ValueError(f"Please enter {field} between 0 and 100.")
    return value


# ---- Emergency fund ------------------------------------------------------

def emergency_fund(monthly_essentials, current_savings, monthly_saving, target_months):
    """How big the fund should be, how far along you are, and how long
    it takes at your current monthly saving."""
    target = round(monthly_essentials * target_months, 2)
    gap = round(max(0.0, target - current_savings), 2)
    covered = round(current_savings / monthly_essentials, 1) if monthly_essentials else 0.0
    if gap == 0:
        months_to_goal = 0
    elif monthly_saving > 0:
        months_to_goal = ceil(gap / monthly_saving)
    else:
        months_to_goal = None
    milestones = []
    for m in (1, 3, 6):
        amount = monthly_essentials * m
        if current_savings >= amount:
            when = 0
        elif monthly_saving > 0:
            when = ceil((amount - current_savings) / monthly_saving)
        else:
            when = None
        milestones.append({"months_covered": m, "amount": round(amount, 2), "months_away": when})
    return {
        "target": target,
        "gap": gap,
        "months_covered_now": covered,
        "months_to_goal": months_to_goal,
        "progress_percent": min(100, round(100 * current_savings / target)) if target else 100,
        "milestones": milestones,
    }


# ---- Debt payoff ---------------------------------------------------------

@dataclass
class Debt:
    name: str
    balance: float
    apr: float          # percent per year
    minimum: float      # monthly minimum payment


def _order(debts, method):
    if method == "avalanche":
        return sorted(debts, key=lambda d: (-d.apr, d.balance))
    return sorted(debts, key=lambda d: (d.balance, -d.apr))


def payoff_plan(debts, extra, method):
    """Simulate paying every minimum plus `extra` each month, with the
    extra (and each paid-off debt's minimum) going to one target debt.

    avalanche = highest interest rate first; snowball = smallest balance first.
    Returns months, total interest and the month each debt is paid off.
    """
    balances = {d.name: d.balance for d in debts}
    order = [d.name for d in _order(debts, method)]
    by_name = {d.name: d for d in debts}
    budget = sum(d.minimum for d in debts) + extra
    total_interest = 0.0
    paid_off = {}
    month = 0

    while any(b > 0.005 for b in balances.values()):
        month += 1
        if month > MAX_MONTHS:
            return {"method": method, "months": None, "total_interest": None,
                    "paid_off": paid_off, "order": order}
        # interest
        for name, bal in balances.items():
            if bal > 0:
                interest = bal * by_name[name].apr / 100 / 12
                balances[name] = bal + interest
                total_interest += interest
        # minimums first
        money = budget
        for name in order:
            if balances[name] > 0:
                pay = min(by_name[name].minimum, balances[name], money)
                balances[name] -= pay
                money -= pay
        # everything left goes to the target debts in order
        for name in order:
            if money <= 0:
                break
            if balances[name] > 0:
                pay = min(balances[name], money)
                balances[name] -= pay
                money -= pay
        for name in order:
            if name not in paid_off and balances[name] <= 0.005:
                balances[name] = 0.0
                paid_off[name] = month

    return {
        "method": method,
        "months": month,
        "total_interest": round(total_interest, 2),
        "paid_off": paid_off,
        "order": order,
    }


def compare_methods(debts, extra):
    avalanche = payoff_plan(debts, extra, "avalanche")
    snowball = payoff_plan(debts, extra, "snowball")
    minimums_only = payoff_plan(debts, 0, "avalanche") if extra > 0 else None
    return {"avalanche": avalanche, "snowball": snowball, "minimums_only": minimums_only}
