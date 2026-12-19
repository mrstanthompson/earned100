"""The weekly 5-minute check-in. No dependencies, so it can be tested alone.

Members answer three quick questions about their week and pick one small
step for the next. Check-ins are private: only the member sees them.
"""

from datetime import date, timedelta

SPENDING = {
    "on_plan": "I stayed on plan",
    "mostly": "Mostly on plan",
    "over": "I went over",
    "not_tracked": "I didn't track it this week",
}
SAVED = {
    "yes": "Yes, I put something toward savings or debt",
    "not_this_week": "Not this week",
}
FEELING = {
    "steady": "Steady",
    "okay": "Okay",
    "stressed": "Stressed",
}
STEPS = {
    "track_3_days": "Write down what I spend for 3 days",
    "auto_save": "Set up an automatic transfer to savings, even a small one",
    "cancel_one": "Cancel or pause one subscription I don't use",
    "extra_payment": "Make one extra payment on a debt",
    "check_credit": "Check my credit report for mistakes",
    "meal_plan": "Plan meals to cut one takeout order",
    "bill_review": "Look over one bill and see if it can be lower",
    "sell_one": "Sell or return one thing I don't need",
    "learn_15": "Spend 15 minutes learning about investing or retirement",
    "budget_reset": "Set my budget for next week",
}

MAX_NOTE = 280


def week_start(day):
    """The Monday of the week that holds day."""
    return day - timedelta(days=day.weekday())


def clean_checkin(spending, saved, feeling, step, note=""):
    """Return (checkin, error)."""
    note = (note or "").strip()
    if spending not in SPENDING or saved not in SAVED or feeling not in FEELING:
        return None, "Please answer all three questions."
    if step not in STEPS:
        return None, "Please pick one small step for next week."
    if len(note) > MAX_NOTE:
        return None, f"Please keep your note under {MAX_NOTE} characters."
    return {"spending": spending, "saved": saved, "feeling": feeling, "step": step, "note": note}, None


def streak(week_starts, today):
    """How many weeks in a row, ending this week or last week, have a check-in."""
    weeks = {w if isinstance(w, date) else date.fromisoformat(w) for w in week_starts}
    current = week_start(today)
    if current not in weeks:
        current -= timedelta(days=7)
    count = 0
    while current in weeks:
        count += 1
        current -= timedelta(days=7)
    return count


def encouragement(checkin, weeks_in_a_row):
    """A short, warm note after a check-in. Never advice; just encouragement."""
    lines = []
    if checkin["spending"] in ("on_plan", "mostly") and checkin["saved"] == "yes":
        lines.append("That's a strong week. Staying close to plan and moving money forward is exactly how progress happens.")
    elif checkin["saved"] == "yes":
        lines.append("You moved money toward your goals this week. That counts, even when spending runs over.")
    elif checkin["spending"] in ("on_plan", "mostly"):
        lines.append("You stayed close to your plan this week. That steadiness is what makes the bigger steps possible.")
    elif checkin["spending"] == "not_tracked":
        lines.append("Checking in when you didn't track is honest, and honesty is where change starts.")
    else:
        lines.append("Some weeks are harder than others. Showing up to check in is a step in itself.")

    if checkin["feeling"] == "stressed":
        lines.append("Money stress is real, and you're not alone in it. One small step is enough for next week.")

    if weeks_in_a_row >= 2:
        lines.append(f"You've checked in {weeks_in_a_row} weeks in a row. Keep it going.")
    return lines
