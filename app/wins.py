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
MAX_NAME = 20
MAX_POSTS_PER_DAY = 3

PENDING, APPROVED, DECLINED = "pending", "approved", "declined"

# Earned100 is open to members 13 and up, so posts and replies can't carry
# anything that lets members find or contact each other. Every post and
# reply is also reviewed by the owner before it shows.

_LONG_NUMBER = re.compile(r"\d[\d\s().-]{7,}\d")       # account, card or phone numbers
_SHORT_PHONE = re.compile(r"\b\d{3}[\s.-]\d{4}\b")     # 555-1234
_ZIP = re.compile(r"\b\d{5}(-\d{4})?\b")
_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+|\b(at|@)\s*(gmail|yahoo|hotmail|outlook|icloud)\b", re.I)
_LINK = re.compile(r"(https?://|www\.|\.(com|net|org|io|me|co|gg|ly|app)\b|\bdot\s*com\b)", re.I)
_HANDLE = re.compile(r"(^|[\s(])@\w")
_ADDRESS = re.compile(
    r"\b\d{1,5}\s+(\w+\s+){0,3}(street|st|avenue|ave|road|rd|boulevard|blvd|lane|ln|drive|dr|"
    r"court|ct|way|place|pl|parkway|pkwy|circle|cir|terrace|highway|hwy)\b\.?", re.I)
_CONTACT_WORDS = re.compile(
    r"\b(snap\s*chat|snap me|snap is|insta(gram)?|ig handle|tik\s*tok|discord|whats\s*app|telegram|kik|"
    r"facebook|fb|messenger|twitter|threads app|reddit|youtube|twitch|roblox|xbox gamertag|psn|"
    r"signal app|wechat|line app|venmo|cash\s*app|cashtag|paypal|zelle|"
    r"dm me|dms|direct message|message me|text me|call me|email me|e-mail me|add me|hit me up|"
    r"reach me|contact me|find me|follow me|my number|my phone|my email|my handle|my username|my user name|"
    r"my socials|my profile|meet up|meetup|meet me|hang out)\b", re.I)
_PLACE_WORDS = re.compile(
    r"\b(i live (in|on|at|near|by)|we live (in|on|at|near|by)|my address|my street|my house is|my apartment|"
    r"my neighborhood|zip code|zipcode|postal code|my town is|my city is|"
    r"my school|i go to|i attend|high school|middle school|elementary school|junior high|"
    r"school is called|class of 20\d\d|grade at|my teacher|my last name|my full name|my real name|"
    r"my birthday is|i was born on|years old)\b", re.I)


def private_info_problem(text):
    """A plain-words reason the text can't be posted, or None."""
    if _EMAIL.search(text):
        return "Please take out email addresses. To keep everyone safe, members can't share contact details here."
    if _LINK.search(text) :
        return "Please take out links and website names. The wins wall is for your story."
    if _HANDLE.search(text) or _CONTACT_WORDS.search(text):
        return ("Please take out social media, app names, usernames and ways to contact you. "
                "To keep everyone safe, members can't contact each other through Earned100.")
    if _LONG_NUMBER.search(text) or _SHORT_PHONE.search(text):
        return "Please take out long numbers like phone, account or card numbers."
    if _ADDRESS.search(text) or _ZIP.search(text) or _PLACE_WORDS.search(text):
        return ("Please take out details about where you live or go to school, your age, "
                "your full name and zip codes. Your story is all we need.")
    return None


_NAME = re.compile(r"^[^\W\d_](?:[^\W\d_]|['-]){0,19}$")  # one word of letters


def name_problem(display_name):
    """Display names are one first name or nickname, letters only."""
    if not _NAME.match(display_name or "") or private_info_problem(display_name):
        return "Please use a first name or nickname: one word, letters only, up to 20 letters."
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
    if name_problem(display_name):
        return None, name_problem(display_name)
    for text in (title, body):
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
    if name_problem(display_name):
        return None, name_problem(display_name)
    for text in (body,):
        problem = private_info_problem(text)
        if problem:
            return None, problem
    return {"body": body, "display_name": display_name}, None


def too_many_replies_today(created_times, now):
    return sum(1 for t in created_times if t >= now - 86400) >= MAX_REPLIES_PER_DAY
