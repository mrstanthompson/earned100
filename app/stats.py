"""Owner stats: plain counts the site owner can see, with nothing about
who did what. Plain Python, so it can be tested without a database."""

from datetime import date, datetime, timedelta, timezone

COUNTED = {
    "visitor": "Visitors",
    "page_view": "Page visits",
    "from_outside": "Visits from other sites",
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


# Pages that are not counted as visits: pictures, files for browsers and
# search engines, and private owner pages.
SKIP_PREFIXES = ("/og/", "/favicon", "/robots.txt", "/sitemap.xml", "/owner/", "/wins/review")
BOT_WORDS = ("bot", "crawl", "spider", "slurp", "preview", "monitor", "curl", "python", "headless")


def is_counted_visit(method, path, status, content_type, user_agent):
    """True for a person's successful view of an HTML page."""
    if method != "GET" or status != 200 or not (content_type or "").startswith("text/html"):
        return False
    if any(path.startswith(p) for p in SKIP_PREFIXES):
        return False
    agent = (user_agent or "").lower()
    return bool(agent) and not any(w in agent for w in BOT_WORDS)


def came_from_outside(referer, own_host="earned100.com"):
    """True when the visit arrived from another website, like a search
    engine or a shared link. Only this yes or no is used; the address
    itself is never stored."""
    if not referer:
        return False
    try:
        from urllib.parse import urlparse
        host = (urlparse(referer).hostname or "").lower()
    except ValueError:
        return False
    return bool(host) and host != own_host and not host.endswith("." + own_host)


# A visitor is counted once a day with a small cookie that holds only
# today's date, never an ID, so no one can be followed from day to day.
VISIT_COOKIE = "e100_seen"


def is_new_visitor_today(cookie_value, today_iso):
    return cookie_value != today_iso
