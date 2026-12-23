"""Monthly progress report for Earned100 Plus members.

Pulls together what a member already saved: their scores, weekly
check-ins, savings goals and bills, for one calendar month, and picks
the next three steps from their newest saved score. Nothing new is
collected. Plain Python, so it can be tested without a database.
"""

import calendar
from datetime import date
from html import escape

from app import history
from app.goals import dollars
from app.mailer import SITE
from app.plan import STEPS
from app.scoring import CATEGORIES

MONTHS_BACK = 6
_FIELD_BY_NAME = {c.name: c for c in CATEGORIES}


def month_key(year, month):
    return f"{year:04d}-{month:02d}"


def parse_month(text, today):
    """(year, month) from "YYYY-MM", limited to this month and the
    MONTHS_BACK months before it; anything else means this month."""
    choices = recent_months(today)
    try:
        year, month = (int(p) for p in (text or "").split("-"))
    except ValueError:
        return choices[0]
    return (year, month) if (year, month) in choices else choices[0]


def recent_months(today, count=MONTHS_BACK + 1):
    out, year, month = [], today.year, today.month
    for _ in range(count):
        out.append((year, month))
        year, month = (year - 1, 12) if month == 1 else (year, month - 1)
    return out


def previous_month(today):
    return recent_months(today, 2)[1]


def _in_month(iso, year, month):
    return (iso or "").startswith(month_key(year, month))


def next_steps(parts, count=3):
    """Up to `count` steps from the areas with the most points left.
    parts maps area name to points, as saved with a score."""
    gaps = []
    for name, points in parts.items():
        cat = _FIELD_BY_NAME.get(name)
        if not cat or cat.field not in STEPS:
            continue
        left = cat.max_points - points
        if left > 0:
            gaps.append((-left, name, cat, points))
    steps = []
    for _, name, cat, points in sorted(gaps)[:count]:
        tier = "start" if points < cat.max_points / 2 else "grow"
        text, link, words = STEPS[cat.field][tier][0]
        steps.append({"area": name, "text": text, "link": link, "words": words})
    return steps


def build_report(year, month, scores, checkin_weeks, goals, entries, bills):
    """The report as a dict.

    scores: newest first, dicts with saved_on, score, level, parts (JSON).
    checkin_weeks: dicts with week_start and saved ("yes" or not).
    goals: dicts with name, target_cents, saved_cents, completed_on.
    entries: goal entries, dicts with amount_cents and logged_on.
    bills: dicts with paid_month.
    """
    key = month_key(year, month)
    last_day = date(year, month, calendar.monthrange(year, month)[1]).isoformat()
    first_day = date(year, month, 1).isoformat()

    upto = [s for s in scores if s["saved_on"] <= last_day]
    in_month = [s for s in upto if s["saved_on"] >= first_day]
    before = [s for s in upto if s["saved_on"] < first_day]
    latest = upto[0] if upto else None
    change = None
    if in_month and before:
        change = in_month[0]["score"] - before[0]["score"]

    weeks = [c for c in checkin_weeks if _in_month(c["week_start"], year, month)]
    added = sum(e["amount_cents"] for e in entries if _in_month(e["logged_on"], year, month))
    reached = [g["name"] for g in goals if _in_month(g.get("completed_on"), year, month)]
    paid = sum(1 for b in bills if b.get("paid_month") == key)

    return {
        "label": f"{calendar.month_name[month]} {year}",
        "key": key,
        "latest": latest,
        "saved_this_month": bool(in_month),
        "change": change,
        "checkins": len(weeks),
        "saved_weeks": sum(1 for c in weeks if c.get("saved") == "yes"),
        "goal_added_cents": added,
        "goals_reached": reached,
        "bills_paid": paid,
        "bills_total": len(bills),
        "steps": next_steps(history.parts_from_json(latest["parts"])) if latest else [],
    }


def score_line(r):
    if not r["latest"]:
        return "Save a score to see how it moves from month to month."
    if r["change"] is None:
        if r["saved_this_month"]:
            return f'Your score is {r["latest"]["score"]}. Save one next month to see the change.'
        return f'Your last saved score was {r["latest"]["score"]}. Retake the assessment to see where you are now.'
    d = r["change"]
    if d > 0:
        return f'Your score is {r["latest"]["score"]}, up {d} point{"s" if d != 1 else ""}. Well done.'
    if d < 0:
        return f'Your score is {r["latest"]["score"]}, down {-d} point{"s" if d != -1 else ""}. A new month is a fresh start.'
    return f'Your score held steady at {r["latest"]["score"]}.'


def highlights(r):
    """Short, warm lines about the month, for the page and the email."""
    lines = [score_line(r)]
    if r["checkins"]:
        lines.append(f'You checked in {r["checkins"]} week{"s" if r["checkins"] != 1 else ""}'
                     + (f', and moved money forward in {r["saved_weeks"]} of them.' if r["saved_weeks"] else '.'))
    else:
        lines.append("No weekly check-ins this month. Five minutes a week keeps you on track.")
    if r["goal_added_cents"] > 0:
        lines.append(f'You added {dollars(r["goal_added_cents"])} to your savings goals.')
    for name in r["goals_reached"]:
        lines.append(f"You reached your goal: {name}.")
    if r["bills_total"]:
        lines.append(f'You marked {r["bills_paid"]} of {r["bills_total"]} bills paid.')
    return lines


def build_email(r):
    """A short email pointing to the full report. Holds no goal names or
    bill details, so a glance at a lock screen shows little."""
    link = f'{SITE}/my-report?month={r["key"]}'
    subject = f'Your Earned100 report for {r["label"]}'
    lines = [score_line(r)]
    if r["checkins"]:
        lines.append(f'You checked in {r["checkins"]} week{"s" if r["checkins"] != 1 else ""}.')
    text = (f'Here\'s your Earned100 progress for {r["label"]}.\n\n' + "\n".join(lines)
            + f"\n\nSee your full report and next three steps: {link}\n\n"
            "You're getting this because you turned on monthly report emails in Earned100 Plus. "
            f"You can turn them off on your report page: {SITE}/my-report\n")
    items = "".join(f"<p>{escape(line)}</p>" for line in lines)
    html = f"""<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#17261F">
<h2 style="color:#1F4D3A">Your {escape(r["label"])} report</h2>
{items}
<p><a href="{escape(link)}" style="display:inline-block;background:#1F4D3A;color:#fff;padding:12px 22px;border-radius:8px;text-decoration:none;font-weight:bold">See my report</a></p>
<p style="font-size:13px;color:#5b6878">You're getting this because you turned on monthly report emails in Earned100 Plus.
You can <a href="{escape(SITE)}/my-report">turn them off on your report page</a>.</p>
</div>"""
    return {"subject": subject, "html": html, "text": text, "headers": {}}
