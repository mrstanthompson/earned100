"""The 30-day action plan: one small step a day, built from a person's score.

The plan is made from the six assessment answers. Areas with the most
points still to earn come first, and steps rotate between them so no
single area takes over the month. Every seventh day is a short check-in,
and day 30 is a fresh look at the score.

Plain Python with no dependencies, so it can be tested on its own.
Nothing here is stored: the plan is rebuilt from the answers each time.
"""

from app.scoring import CATEGORIES, score_answers

PLAN_DAYS = 30
CHECKIN_DAYS = (7, 14, 21, 28)

# Each step is (text, link or None, link words or None).
# "start" steps are for someone near the bottom of an area, "grow" steps
# for someone already partway up it.
STEPS = {
    "savings": {
        "start": [
            ("Write down your essential monthly bills: housing, utilities, food, getting to work and insurance.", None, None),
            ("Choose one savings account to use only for emergencies, separate from your everyday spending.", None, None),
            ("Set up an automatic transfer to that savings on payday, even $10 or $25.", None, None),
            ("Give your emergency fund a first target, like $500, and write it where you'll see it.", None, None),
            ("Find one thing to skip or sell this week, and move that money into savings.", None, None),
            ("See your full goal with the emergency fund calculator.", "/calculators/emergency-fund", "Open the calculator"),
        ],
        "grow": [
            ("Update your 3-month and 6-month targets with the emergency fund calculator.", "/calculators/emergency-fund", "Open the calculator"),
            ("Raise your automatic savings transfer a little, even by $10.", None, None),
            ("Check what interest rate your savings earns, and compare it with other accounts.", None, None),
            ("Write down what counts as an emergency for you, so the fund stays ready for it.", None, None),
            ("Decide that your next refund, gift or bonus goes straight to savings.", None, None),
        ],
    },
    "savings_rate": {
        "start": [
            ("Look at last month's statement and circle every subscription or repeat charge.", None, None),
            ("Cancel or pause one charge you don't really use.", None, None),
            ("Move what that charge cost into savings, so the savings is real.", None, None),
            ("Try one no-spend day: only essentials, nothing extra.", None, None),
            ("Plan three days of meals to cut down on takeout.", None, None),
            ("Split your pay into needs, wants and savings with the budget builder.", "/calculators/budget", "Build my budget"),
        ],
        "grow": [
            ("Raise the share of your pay you save by 1%.", None, None),
            ("Compare your needs, wants and savings with the budget builder.", "/calculators/budget", "Build my budget"),
            ("Call one provider, like phone, internet or insurance, and ask for a better rate.", None, None),
            ("Decide now where your next raise or bonus will go.", None, None),
            ("Wait 48 hours before any purchase over $50 that isn't essential.", None, None),
        ],
    },
    "debt_health": {
        "start": [
            ("List every debt with its balance, interest rate, minimum payment and due date.", None, None),
            ("Call one lender before the next due date and ask about a hardship plan or a lower payment.", None, None),
            ("Set up autopay or a reminder for at least the minimum on each debt.", None, None),
            ("Put your highest-rate card out of reach for the rest of this month.", None, None),
            ("Pick avalanche or snowball with the debt payoff planner.", "/calculators/debt-payoff", "Open the planner"),
            ("Read the steps for falling behind, and find free nonprofit credit counseling.", "/first-aid#behind", "Open money first aid"),
        ],
        "grow": [
            ("See your debt-free date with the debt payoff planner.", "/calculators/debt-payoff", "Open the planner"),
            ("Add a small extra payment to your highest-rate balance.", None, None),
            ("Call your card company and ask for a lower interest rate.", None, None),
            ("Plan where each payment goes once a debt is paid off: roll it into the next one.", None, None),
            ("Share a paid-down milestone on the wins wall.", "/wins", "See the wins wall"),
        ],
    },
    "budgeting": {
        "start": [
            ("Put a 20-minute money check-in on your calendar, on the same day each month.", None, None),
            ("Sort last month's spending into five simple groups.", None, None),
            ("Write down your three biggest money goals.", None, None),
        ],
        "grow": [
            ("Look back at your three money goals and update one.", None, None),
            ("Compare this month's spending with last month's, and note one change.", None, None),
        ],
    },
    "credit_score": {
        "start": [
            ("Get your free credit reports at AnnualCreditReport.com, the only official site for them.", "https://www.annualcreditreport.com/", "Go to AnnualCreditReport.com"),
            ("Read each report and mark any account you don't recognize.", None, None),
            ("Dispute any mistake with the credit bureau that shows it.", None, None),
            ("Set every bill to autopay or a reminder so nothing is paid late.", None, None),
            ("See whether your bank or card company shows your credit score for free.", None, None),
        ],
        "grow": [
            ("Check each card's balance against its limit, and aim for under 30%.", None, None),
            ("Pick a date to pull your free credit reports again.", None, None),
            ("Skip opening any new account you don't need this month.", None, None),
        ],
    },
    "investing": {
        "start": [
            ("Find out whether your job offers a retirement plan and an employer match.", None, None),
            ("Learn how your employer's match works and how much it is.", None, None),
            ("Pick a small amount you could set aside for the long term each month.", None, None),
        ],
        "grow": [
            ("Make your long-term contribution automatic.", None, None),
            ("Raise your contribution by 1% of your pay.", None, None),
            ("Check that the beneficiaries on your accounts are up to date.", None, None),
            ("Look up the fees on your retirement account.", None, None),
        ],
    },
}

FIRST_DAY = ("Write down why you want more money security, in one sentence. Keep it where you'll see it.", None, None)
CHECKIN = ("Take 10 minutes for a weekly check-in: what went well, and what's next?", "/checkin", "Open the weekly check-in")
LAST_DAY = ("Retake your Earned100 score and see how far you've come.", "/assessment", "Retake the assessment")

# Used when the areas run out of steps, for people already near the top.
KEEP_GOING = [
    ("Celebrate one thing you've built, and write down how you did it.", None, None),
    ("Read the money first aid page so you know where to turn if something goes wrong.", "/first-aid", "Open money first aid"),
    ("Look at your automatic transfers and make sure each one still fits.", None, None),
    ("Check that the beneficiaries on your accounts are up to date.", None, None),
    ("Pull your free credit reports at AnnualCreditReport.com and look for anything you don't recognize.", "https://www.annualcreditreport.com/", "Go to AnnualCreditReport.com"),
    ("Take the protection checkup and finish one step from it.", "/protect", "Open the protection checkup"),
    ("Write down where your important accounts are, so someone you trust could find them in an emergency.", None, None),
    ("Review your insurance and make sure it still fits your life.", None, None),
    ("Share one habit that's working for you on the wins wall.", "/wins", "See the wins wall"),
    ("Pick one bigger goal for next year and give it a target date.", None, None),
    ("Look up the fees on your savings and investment accounts.", None, None),
    ("Teach one money habit to someone you care about.", None, None),
]
REST_DAY = ("Rest day. Nothing to do today, so enjoy the ground you've built.", None, None)


def _gap_order(answers):
    """The areas with points left to earn, biggest gap first."""
    result = score_answers(answers)
    by_field = {c["field"]: c for c in result["categories"]}
    order = []
    for cat in CATEGORIES:
        got = by_field[cat.field]["points"]
        gap = cat.max_points - got
        if gap > 0:
            tier = "start" if got < cat.max_points / 2 else "grow"
            order.append((gap, cat.max_points, cat.field, cat.name, tier))
    order.sort(key=lambda o: (-o[0], -o[1]))
    return result, order


def build_plan(answers):
    """Return the score result and a list of 30 days.

    Each day is a dict with day, area, text, link and link_text.
    Raises ValueError for missing or unknown answers, like score_answers.
    """
    result, order = _gap_order(answers)
    queues = [(name, list(STEPS[field][tier])) for _, _, field, name, tier in order]

    slots = [d for d in range(2, PLAN_DAYS) if d not in CHECKIN_DAYS]
    picked = []
    # Take steps in turn from each area, biggest gap first, so the month
    # mixes areas. The top two areas get a second step each round.
    while len(picked) < len(slots) and any(q for _, q in queues):
        for i, (name, queue) in enumerate(queues):
            for _ in range(2 if i < 2 else 1):
                if queue and len(picked) < len(slots):
                    picked.append((name, queue.pop(0)))
    for step in KEEP_GOING:
        if len(picked) < len(slots):
            picked.append(("Keep going", step))
    # Spread any rest days through the month instead of bunching them at the end.
    rest = len(slots) - len(picked)
    steps, mixed, placed = iter(picked), [], 0
    for i in range(len(slots)):
        if (i + 1) * rest // len(slots) > placed:
            mixed.append(("Rest", REST_DAY))
            placed += 1
        else:
            mixed.append(next(steps))
    picked = mixed

    days = {1: ("Your why", FIRST_DAY), PLAN_DAYS: ("Your score", LAST_DAY)}
    for d in CHECKIN_DAYS:
        days[d] = ("Check-in", CHECKIN)
    for d, item in zip(slots, picked):
        days[d] = item

    plan = []
    for d in range(1, PLAN_DAYS + 1):
        area, (text, link, link_text) = days[d]
        plan.append({"day": d, "area": area, "text": text, "link": link, "link_text": link_text})
    return result, plan
