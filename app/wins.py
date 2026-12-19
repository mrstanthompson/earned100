"""Rules for the Earned100 wins wall. No dependencies, so they can be tested alone.

Members share wins with a name they choose and, if they like, their level.
Posts show only after the owner approves them, and dollar amounts aren't
needed: the level says how far someone has come.
"""

import re

from app.scoring import LEVELS

POST_TYPES = {
    "small_win": ("Small win", "What did you accomplish? Why does it matter to you?"),
    "progress_update": ("Progress update", "What goal are you working on, where did you start and where are you now?"),
    "lesson_learned": ("Lesson learned", "What did you learn, and how could it help someone else?"),
    "milestone": ("Milestone", "What milestone did you reach, how long did it take, and what advice would you give?"),
}

MAX_TITLE = 120
MAX_BODY = 1000
MAX_NAME = 40
MAX_POSTS_PER_DAY = 3

PENDING, APPROVED, DECLINED = "pending", "approved", "declined"

_LONG_NUMBER = re.compile(r"\d[\d\s-]{7,}\d")          # account, card or phone numbers
_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
_LINK = re.compile(r"(https?://|www\.|\.com\b|\.net\b|\.org\b)", re.I)


def private_info_problem(text):
    """A plain-words reason the text can't be posted, or None."""
    if _LONG_NUMBER.search(text):
        return "Please take out long numbers like account, card or phone numbers."
    if _EMAIL.search(text):
        return "Please take out email addresses."
    if _LINK.search(text):
        return "Please take out links. The wins wall is for your story."
    return None


def clean_post(post_type, title, body, display_name, level):
    """Return (post, error). post is a dict ready to save; error is a message."""
    post_type = (post_type or "").strip()
    title = " ".join((title or "").split())
    body = (body or "").strip().replace("\r\n", "\n")
    display_name = " ".join((display_name or "").split())
    level = (level or "").strip()

    if post_type not in POST_TYPES:
        return None, "Please pick what kind of post this is."
    if not title or not body or not display_name:
        return None, "Please fill in a title, your story and the name to show."
    if len(title) > MAX_TITLE or len(body) > MAX_BODY or len(display_name) > MAX_NAME:
        return None, f"Please keep the title under {MAX_TITLE} characters and the story under {MAX_BODY}."
    if level and level not in level_names():
        return None, "Please pick a level from the list."
    for text in (title, body, display_name):
        problem = private_info_problem(text)
        if problem:
            return None, problem
    return {"post_type": post_type, "title": title, "body": body,
            "display_name": display_name, "level": level}, None


def level_names():
    """Level names from the scorer, highest first."""
    return [name for _, name, _ in sorted(LEVELS, reverse=True)]


def too_many_today(created_times, now):
    return sum(1 for t in created_times if t >= now - 86400) >= MAX_POSTS_PER_DAY


def is_owner(email, owner_setting):
    """True when the signed-in email is listed in the OWNER_EMAIL setting
    (one address, or several separated by commas)."""
    if not email or not owner_setting:
        return False
    owners = {a.strip().lower() for a in owner_setting.split(",") if a.strip()}
    return email.strip().lower() in owners


# ---- Cheers and replies ------------------------------------------------------

MAX_REPLY = 500
MAX_REPLIES_PER_DAY = 10

REPLY_IDEAS = [
    "Cheer them on: what about this win stands out to you?",
    "Share what helped you with something similar.",
    "Ask what helped them most, so others can learn too.",
]


def clean_reply(body, display_name):
    """Return (reply, error) for a reply to a win."""
    body = (body or "").strip().replace("\r\n", "\n")
    display_name = " ".join((display_name or "").split())
    if not body or not display_name:
        return None, "Please write your reply and the name to show."
    if len(body) > MAX_REPLY or len(display_name) > MAX_NAME:
        return None, f"Please keep your reply under {MAX_REPLY} characters."
    for text in (body, display_name):
        problem = private_info_problem(text)
        if problem:
            return None, problem
    return {"body": body, "display_name": display_name}, None


def too_many_replies_today(created_times, now):
    return sum(1 for t in created_times if t >= now - 86400) >= MAX_REPLIES_PER_DAY
