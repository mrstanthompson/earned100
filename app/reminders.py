"""Monthly reminder signups: rules that don't need a database or web server.

We keep only what a reminder needs: the email address, when the person
signed up, and a private token for the unsubscribe link. No score or
answers are stored with the email.
"""

import os
import re
import secrets

# Plain addresses only. This also keeps commas, quotes and spreadsheet
# formulas out of the owner's CSV list.
EMAIL_RE = re.compile(r"^[a-z0-9][a-z0-9._%+-]{0,63}@[a-z0-9-]+(\.[a-z0-9-]+)+$")


def signups_enabled():
    """Signups only show when a database is configured, so the live site
    never offers a form it can't save."""
    return bool(os.environ.get("DATABASE_URL"))


def clean_email(raw):
    """Return the email in lower case if it looks valid, else None."""
    email = (raw or "").strip().lower()
    if len(email) > 254 or not EMAIL_RE.match(email):
        return None
    return email


def new_token():
    return secrets.token_urlsafe(24)
