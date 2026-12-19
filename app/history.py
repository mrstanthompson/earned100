"""Saved score history: the pieces that can be tested without a database.

Members choose to save a score. Only the total, the level and the points
for each area are kept, never the answers themselves.
"""

import json
from html import escape

from app.scoring import CATEGORIES


def parts_json(result):
    """Points for each area, as a small JSON string to store."""
    return json.dumps({c["name"]: c["points"] for c in result["categories"]}, sort_keys=True)


def parts_from_json(text):
    try:
        data = json.loads(text or "{}")
        return {str(k): float(v) for k, v in data.items()}
    except (ValueError, TypeError, AttributeError):
        return {}


def change_text(scores):
    """A warm line comparing the newest saved score with the one before.
    scores is newest first, each a dict with "score"."""
    if not scores:
        return "Save your first score to start your history."
    if len(scores) == 1:
        return "This is your starting point. Every future score builds on it."
    diff = scores[0]["score"] - scores[1]["score"]
    if diff > 0:
        return f"Up {diff} point{'s' if diff != 1 else ''} since your last saved score. Well done."
    if diff < 0:
        return f"Down {-diff} point{'s' if diff != -1 else ''} since your last saved score. Every month is a fresh start."
    return "Holding steady since your last saved score."


def chart_svg(scores, width=640, height=220):
    """A simple line chart of scores, oldest on the left. scores is newest first.
    Returns an inline SVG string, or an empty string with fewer than 2 scores."""
    points = list(reversed(scores[:12]))
    if len(points) < 2:
        return ""
    pad_l, pad_r, pad_t, pad_b = 36, 16, 16, 36
    w, h = width - pad_l - pad_r, height - pad_t - pad_b
    step = w / (len(points) - 1)

    def xy(i, score):
        return pad_l + i * step, pad_t + h - h * max(0, min(100, score)) / 100

    coords = [xy(i, p["score"]) for i, p in enumerate(points)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    grid = "".join(
        f'<line x1="{pad_l}" x2="{width - pad_r}" y1="{pad_t + h - h * v / 100:.1f}" y2="{pad_t + h - h * v / 100:.1f}" '
        f'stroke="#CFE6D6"/><text x="{pad_l - 8}" y="{pad_t + h - h * v / 100 + 4:.1f}" text-anchor="end" '
        f'font-size="12" fill="#4D5A53">{v}</text>'
        for v in (0, 25, 50, 75, 100))
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#1F4D3A"><title>{escape(p["saved_on"])}: {int(p["score"])}</title></circle>'
        for (x, y), p in zip(coords, points))
    labels = "".join(
        f'<text x="{x:.1f}" y="{height - 12}" text-anchor="middle" font-size="12" fill="#4D5A53">{escape(_short(p["saved_on"]))}</text>'
        for (x, _), p in zip(coords, points))
    return (f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" '
            f'aria-label="Your saved scores over time">{grid}'
            f'<polyline points="{line}" fill="none" stroke="#1F4D3A" stroke-width="3" stroke-linejoin="round"/>'
            f'{dots}{labels}</svg>')


def _short(iso):
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    try:
        year, month, day = iso.split("-")
        return f"{months[int(month) - 1]} {int(day)}"
    except (ValueError, IndexError):
        return iso


AREA_NAMES = [c.name for c in CATEGORIES]
