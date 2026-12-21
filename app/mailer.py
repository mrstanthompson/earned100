"""Monthly reminder emails, sent through Resend's email API.

Needs the RESEND_API_KEY environment variable. The sending address comes
from REMINDER_FROM (default "Earned100 <hello@earned100.com>"), and that
domain must be verified in Resend first.

Uses only the Python standard library, so nothing new to install.
"""

import json
import os
import time
import urllib.error
import urllib.request
from html import escape

SITE = "https://earned100.com"
RESEND_URL = "https://api.resend.com/emails"
DEFAULT_FROM = "Earned100 <hello@earned100.com>"
REPLY_TO = "hello@earned100.com"
# Resend's free plan allows 100 emails a day; stay under it per run.
MAX_PER_RUN = 95
PAUSE_SECONDS = 0.6
# Resend rejects requests without a User-Agent (403, error code 1010), and
# Python's default "Python-urllib" one is blocked too, so name the site.
USER_AGENT = "earned100/1.0 (+https://earned100.com)"


def stop_link(token):
    return f"{SITE}/reminders/stop?token={token}"


def build_reminder_email(token):
    """Subject, HTML and plain text for one person's monthly reminder."""
    link = stop_link(token)
    subject = "Your monthly Earned100 check-in"
    text = (
        "It's time for your monthly Earned100 check-in.\n\n"
        "Retake the 2-minute assessment to see how your score has moved and "
        "which next step is worth the most points:\n"
        f"{SITE}/assessment\n\n"
        "Small, steady steps add up.\n\n"
        "Earned100 is an educational tool, not personalized investment, tax or legal advice.\n"
        f"Stop these reminders: {link}\n"
    )
    html = f"""<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#1d2733">
<h2 style="color:#12365a">Your monthly Earned100 check-in</h2>
<p>Retake the 2-minute assessment to see how your score has moved and which next step is worth the most points.</p>
<p><a href="{SITE}/assessment" style="display:inline-block;background:#1e8e5a;color:#fff;padding:12px 22px;border-radius:8px;text-decoration:none;font-weight:bold">Take this month's assessment</a></p>
<p>Small, steady steps add up.</p>
<hr style="border:none;border-top:1px solid #e3e8ef">
<p style="font-size:13px;color:#5b6878">Earned100 is an educational tool, not personalized investment, tax or legal advice.<br>
You're getting this because you asked for a monthly reminder. <a href="{escape(link)}">Stop these reminders</a></p>
</div>"""
    headers = {
        "List-Unsubscribe": f"<{link}>",
        "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
    }
    return {"subject": subject, "html": html, "text": text, "headers": headers}


def build_signin_email(link):
    """The one-time sign-in email."""
    subject = "Your Earned100 sign-in link"
    text = (
        "Here's your link to sign in to Earned100:\n"
        f"{link}\n\n"
        "It works once and expires in 15 minutes.\n"
        "If you didn't ask for this, you can ignore this email.\n"
    )
    html = f"""<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#1d2733">
<h2 style="color:#12365a">Sign in to Earned100</h2>
<p><a href="{escape(link)}" style="display:inline-block;background:#1e8e5a;color:#fff;padding:12px 22px;border-radius:8px;text-decoration:none;font-weight:bold">Sign in</a></p>
<p>This link works once and expires in 15 minutes.</p>
<p style="font-size:13px;color:#5b6878">If you didn't ask for this, you can ignore this email.</p>
</div>"""
    return {"subject": subject, "html": html, "text": text, "headers": {}}


def send_via_resend(to_email, message, api_key, sender=None):
    """Send one email. Returns True on success. Never raises."""
    payload = {
        "from": sender or os.environ.get("REMINDER_FROM", DEFAULT_FROM),
        "to": [to_email],
        "reply_to": REPLY_TO,
        "subject": message["subject"],
        "html": message["html"],
        "text": message["text"],
    }
    if message.get("headers"):
        payload["headers"] = message["headers"]
    request = urllib.request.Request(
        RESEND_URL,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as exc:
        # Log only Resend's short error name and message, never the address.
        print(f"Resend refused an email: HTTP {exc.code} {_resend_reason(exc)}")
        return False
    except Exception as exc:
        print(f"Could not reach Resend: {type(exc).__name__}")
        return False


def _resend_reason(exc):
    """Resend's error name and message from a failed request, kept short."""
    try:
        body = json.loads(exc.read().decode("utf-8", "replace") or "{}")
    except Exception:
        return ""
    if not isinstance(body, dict):
        return ""
    name = str(body.get("name", ""))[:60]
    message = str(body.get("message", ""))[:160]
    if "@" in message:
        message = "(message hidden: it named an address)"
    return f"{name}: {message}".strip(": ")


def send_all(subscribers, send=None, api_key=None, pause=PAUSE_SECONDS, limit=MAX_PER_RUN):
    """Send the reminder to each (email, token) pair, up to `limit`.

    `send` can be replaced in tests. Returns counts; never logs addresses.
    """
    api_key = api_key or os.environ.get("RESEND_API_KEY", "")
    send = send or (lambda to, msg: send_via_resend(to, msg, api_key))
    sent = failed = 0
    subscribers = list(subscribers)
    for email, token in subscribers[:limit]:
        if send(email, build_reminder_email(token)):
            sent += 1
        else:
            failed += 1
        if pause:
            time.sleep(pause)
    return {"sent": sent, "failed": failed, "not_sent_over_limit": max(0, len(subscribers) - limit)}
