"""Shareable score card: a page and picture showing only a score and level.

The share link holds just the score number. The level comes from the
score, and nothing else about the person (answers, email, name) is ever
in the link, the page or the picture.
"""

from app.scoring import LEVELS, level_for

SITE = "https://earned100.com"
LEVEL_NAMES = [name for _, name, _ in sorted(LEVELS)]   # Starting ... Thriving


def clean_score(value):
    """A whole score from 0 to 100, or None."""
    try:
        score = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return score if 0 <= score <= 100 else None


def card_url(score):
    return f"{SITE}/card?score={score}"


def og_image_url(level):
    return f"{SITE}/og/{level.lower()}.png"


def share_text(score):
    level, _ = level_for(score)
    return (f"My Earned100 financial health score is {score} out of 100. I'm {level}. "
            "Where do you stand? It's a free 2-minute check.")


def card(score):
    level, meaning = level_for(score)
    return {"score": score, "level": level, "meaning": meaning,
            "url": card_url(score), "image": og_image_url(level), "text": share_text(score),
            "step": LEVEL_NAMES.index(level)}
