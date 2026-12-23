"""Bill reminder emails for Earned100 Plus members.

Each day, a Plus member who turned reminders on gets one email listing
the unpaid bills due within the next few days. Each bill's due date is
reminded once. The email goes only to the member, and logs never hold
addresses or bill names.
"""

from html import escape

from app import bills as _bills
from app.mailer import SITE

DAY_CHOICES = (1, 3, 5, 7)
DEFAULT_DAYS = 3


def clean_days(value):
    try:
        days = int(str(value).strip())
    except (TypeError, ValueError):
        return DEFAULT_DAYS
    return days if days in DAY_CHOICES else DEFAULT_DAYS


def due_soon(bill, today, days_before):
    """The bill's due date if it's unpaid and due from today to
    `days_before` days from now; otherwise None. Late bills are left out."""
    s = _bills.status(bill, today)
    if s["state"] in ("paid", "late"):
        return None
    return s["due"] if 0 <= s["days"] <= days_before else None


def bills_to_remind(bills, today, days_before, already_sent):
    """(bill, due date) pairs to put in today's email, soonest first.
    `already_sent` holds (bill id, "YYYY-MM-DD") pairs sent before."""
    out = []
    for bill in bills:
        due = due_soon(bill, today, days_before)
        if due and (bill["id"], due.isoformat()) not in already_sent:
            out.append((bill, due))
    return sorted(out, key=lambda pair: (pair[1], pair[0]["name"].lower()))


def _when(due, today):
    days = (due - today).days
    if days == 0:
        return "today"
    if days == 1:
        return f"tomorrow, {due:%A}, {due:%B} {due.day}"
    return f"{due:%A}, {due:%B} {due.day}"


def _line(bill, due, today):
    amount = _bills.dollars(bill["amount_cents"]) if bill["amount_cents"] else "amount varies"
    line = f'{bill["name"]} ({amount}) is due {_when(due, today)}.'
    if bill.get("autopay"):
        line += " It's on autopay, so make sure the money is there."
    return line


def build_email(pairs, today):
    """Subject, HTML and text for one member's reminder email."""
    if len(pairs) == 1:
        bill, due = pairs[0]
        subject = f'{bill["name"]} is due {"today" if due == today else f"{due:%A}"}'
    else:
        subject = f"{len(pairs)} bills are due soon"
    lines = [_line(b, d, today) for b, d in pairs]
    link = f"{SITE}/my-bills"
    text = (
        "Here's what's coming up on your Earned100 bills:\n\n"
        + "\n".join(f"- {line}" for line in lines)
        + f"\n\nAlready paid? Mark it paid on your bills page: {link}\n\n"
        "You're getting this because you turned on bill reminders in Earned100 Plus. "
        f"You can turn them off on your bills page: {link}\n"
    )
    items = "".join(f'<li style="margin:6px 0">{escape(line)}</li>' for line in lines)
    html = f"""<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#17261F">
<h2 style="color:#1F4D3A">Bills coming up</h2>
<ul style="padding-left:20px">{items}</ul>
<p><a href="{escape(link)}" style="display:inline-block;background:#1F4D3A;color:#fff;padding:12px 22px;border-radius:8px;text-decoration:none;font-weight:bold">Open my bills</a></p>
<p style="font-size:13px;color:#5b6878">You're getting this because you turned on bill reminders in Earned100 Plus.
You can <a href="{escape(link)}">turn them off on your bills page</a>.</p>
</div>"""
    return {"subject": subject, "html": html, "text": text, "headers": {}}
