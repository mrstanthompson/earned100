"""Earned100 Score: the single source of truth for the assessment.

The questions, the answer choices, the points each choice earns and the
next-step advice all live here, so the form and the scoring can never
drift apart again.

The score runs from 0 to 100. Category weights follow the original
design (250/200/200/150/100/100 out of 1000), divided by 10.

This module has no dependencies, so it can be tested on its own.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Choice:
    key: str          # value sent by the form
    label: str        # what the person sees
    points: float
    next_step: str    # advice for someone who picked this choice ("" at the top rung)


@dataclass(frozen=True)
class Category:
    field: str        # form field name
    name: str
    question: str
    max_points: int
    choices: tuple


CATEGORIES = (
    Category(
        field="savings",
        name="Safety",
        question="If your paycheck stopped today, how long could your savings cover your essential bills?",
        max_points=25,
        choices=(
            Choice("under_500", "Less than $500", 0,
                   "Open a separate savings account and set up an automatic transfer every payday, even $25."),
            Choice("500_to_1m", "$500 up to 1 month", 10,
                   "Keep the automatic transfer going until you have one full month of essential bills saved."),
            Choice("1_to_2m", "1 to 2 months", 15,
                   "Raise your automatic savings transfer until you reach 3 months of essential bills."),
            Choice("3_to_5m", "3 to 5 months", 20,
                   "Keep building toward 6 months, and make sure the money earns a competitive interest rate."),
            Choice("6m_plus", "6 months or more", 25, ""),
        ),
    ),
    Category(
        field="savings_rate",
        name="Cash Flow",
        question="About what share of your take-home pay do you save or invest each month?",
        max_points=20,
        choices=(
            Choice("0", "0%", 0,
                   "Pick one recurring expense to trim and send that amount to savings automatically."),
            Choice("1_5", "1% to 5%", 5,
                   "Raise your savings by 1% of pay this month, then again next quarter."),
            Choice("6_10", "6% to 10%", 10,
                   "Raise your savings rate by 1% of pay each quarter until you reach 15%."),
            Choice("11_20", "11% to 20%", 15,
                   "Send your next raise or bonus straight to savings before it reaches checking."),
            Choice("20_plus", "More than 20%", 20, ""),
        ),
    ),
    Category(
        field="debt_health",
        name="Debt Health",
        question="Which best describes your debt, not counting a mortgage?",
        max_points=20,
        choices=(
            Choice("behind", "I'm behind on payments", 0,
                   "Call your lenders before the next due date and ask about a hardship or payment plan."),
            Choice("growing", "High-interest debt that keeps growing", 5,
                   "List every debt with its rate, pause new card charges, and pay extra on the highest rate first."),
            Choice("minimums", "I make the minimum payments", 10,
                   "Add even $50 a month above the minimum on your highest-rate balance."),
            Choice("reducing", "I'm actively paying it down", 15,
                   "Keep going, and roll each paid-off payment into the next debt."),
            Choice("free", "No debt besides a mortgage", 20, ""),
        ),
    ),
    Category(
        field="budgeting",
        name="Habits",
        question="How often do you plan or review where your money goes?",
        max_points=15,
        choices=(
            Choice("never", "Never", 0,
                   "Spend 20 minutes listing last month's spending in a few simple categories."),
            Choice("sometimes", "Sometimes", 5,
                   "Put a 20-minute money check-in on your calendar once a month."),
            Choice("usually", "Most months", 10,
                   "Make the check-in a fixed habit on the same day every month."),
            Choice("always", "Every month", 15, ""),
        ),
    ),
    Category(
        field="credit_score",
        name="Credit Health",
        question="Roughly where is your credit score?",
        max_points=10,
        choices=(
            Choice("unknown", "I'm not sure", 2,
                   "Check your score for free through your bank or card issuer, and pull your free credit reports."),
            Choice("below_580", "Below 580", 2,
                   "Get your free credit reports, dispute any errors, and set every bill to autopay."),
            Choice("580_669", "580 to 669", 5,
                   "Pay every bill on time and keep card balances under 30% of their limits."),
            Choice("670_739", "670 to 739", 7.5,
                   "Bring card balances under 10% of their limits."),
            Choice("740_799", "740 to 799", 9,
                   "Keep paying on time and avoid opening accounts you don't need."),
            Choice("800_plus", "800 or higher", 10, ""),
        ),
    ),
    Category(
        field="investing",
        name="Wealth Building",
        question="How do you invest for retirement or the long term?",
        max_points=10,
        choices=(
            Choice("none", "I'm not investing yet", 0,
                   "If your employer offers a retirement match, enroll at least up to the match."),
            Choice("started", "I've opened a retirement account", 2.5,
                   "Set up a fixed monthly contribution, even a small one."),
            Choice("monthly", "I contribute every month", 5,
                   "Keep it going for a full year, and raise it when your pay goes up."),
            Choice("consistent", "Every month for a year or more", 7.5,
                   "Automate it and raise your contribution 1% each year."),
            Choice("automated", "It's automated and grows each year", 10, ""),
        ),
    ),
)

# (minimum score, level name, what it means)
LEVELS = (
    (75, "Wealth Builder", "Your foundation is strong. The work now is protecting and growing it."),
    (50, "Momentum", "The basics are in place. A few focused moves will speed you up."),
    (25, "Builder", "You've started. Each step below adds real stability."),
    (0, "Financially Vulnerable", "Small, steady steps from here will make the biggest difference."),
)


def _choice(category, key):
    for c in category.choices:
        if c.key == key:
            return c
    raise ValueError(f"Unknown answer {key!r} for {category.name}")


def level_for(score):
    for minimum, name, meaning in LEVELS:
        if score >= minimum:
            return name, meaning
    return LEVELS[-1][1], LEVELS[-1][2]


def score_answers(answers):
    """Score a dict of {form field: choice key}.

    Returns the total (0 to 100), the level, each category's points and
    the three next moves worth the most points.
    """
    categories = []
    moves = []

    for cat in CATEGORIES:
        if cat.field not in answers:
            raise ValueError(f"Missing answer for {cat.name}")
        picked = _choice(cat, answers[cat.field])

        categories.append({
            "field": cat.field,
            "name": cat.name,
            "points": picked.points,
            "max_points": cat.max_points,
            "answer": picked.label,
        })

        # The next rung is the cheapest choice that earns more points.
        better = sorted(
            (c for c in cat.choices if c.points > picked.points),
            key=lambda c: c.points,
        )
        if better and picked.next_step:
            moves.append({
                "category": cat.name,
                "action": picked.next_step,
                "points_available": round(better[0].points - picked.points, 1),
                "weight": cat.max_points,
            })

    total = round(sum(c["points"] for c in categories))
    level, meaning = level_for(total)

    moves.sort(key=lambda m: (-m["points_available"], -m["weight"]))
    for m in moves:
        del m["weight"]

    return {
        "score": total,
        "level": level,
        "level_meaning": meaning,
        "categories": categories,
        "next_moves": moves[:3],
    }
