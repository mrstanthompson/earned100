"""Owner stats: plain counts the site owner can see, with nothing about
who did what. Plain Python, so it can be tested without a database."""

from datetime import date, datetime, timedelta, timezone

COUNTED = {
    "assessment": "Assessments finished",
    "plan": "30-day plans made",
    "card_view": "Shared score cards opened",
}
DAYS_SHOWN = 14


def today_pacific(now=None):
    """Today's date in Pacific time, falling back to UTC."""
    now = now or datetime.now(timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        return now.astimezone(ZoneInfo("America/Los_Angeles")).date()
    except Exception:
        return now.date()


def daily_rows(counts, today, days=DAYS_SHOWN):
    """Newest day first: (iso day, {name: count}) for the last `days` days.
    counts maps (iso day, name) to a number."""
    rows = []
    for back in range(days):
        day = (today - timedelta(days=back)).isoformat()
        rows.append((day, {name: counts.get((day, name), 0) for name in COUNTED}))
    return rows


def totals(counts, today, days):
    """Sum of each counted thing over the last `days` days, today included."""
    start = (today - timedelta(days=days - 1)).isoformat()
    out = {name: 0 for name in COUNTED}
    for (day, name), n in counts.items():
        if name in out and start <= day <= today.isoformat():
            out[name] += n
    return out


def all_time(counts):
    out = {name: 0 for name in COUNTED}
    for (_, name), n in counts.items():
        if name in out:
            out[name] += n
    return out
