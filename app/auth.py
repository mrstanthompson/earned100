"""Email sign-in for Earned100 members: one-time links, no passwords.

Only SHA-256 hashes of links and sessions are stored, so a copy of the
database can't be used to sign in as anyone. No dependencies here, so
the rules can be tested on their own.
"""

import hashlib
import secrets
import time

LINK_MINUTES = 15
SESSION_DAYS = 30
MAX_LINKS_PER_WINDOW = 3          # per email address, per LINK_MINUTES
COOKIE_NAME = "e100_session"


def new_secret():
    return secrets.token_urlsafe(32)


def hash_secret(secret):
    return hashlib.sha256((secret or "").encode()).hexdigest()


def now():
    return int(time.time())


def link_expiry(at=None):
    return (at or now()) + LINK_MINUTES * 60


def session_expiry(at=None):
    return (at or now()) + SESSION_DAYS * 24 * 3600


def is_usable(expires_at, used, at=None):
    """A sign-in link works once, before it expires."""
    return not used and (at or now()) < (expires_at or 0)


def too_many_recent(created_times, at=None):
    """True when an address already asked for MAX_LINKS_PER_WINDOW links
    in the last LINK_MINUTES, so the form can't be used to flood an inbox."""
    cutoff = (at or now()) - LINK_MINUTES * 60
    return sum(1 for t in created_times if t >= cutoff) >= MAX_LINKS_PER_WINDOW


def cookie_settings():
    return {
        "key": COOKIE_NAME,
        "httponly": True,
        "secure": True,
        "samesite": "lax",
        "max_age": SESSION_DAYS * 24 * 3600,
        "path": "/",
    }
