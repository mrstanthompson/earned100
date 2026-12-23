"""Earned100 Plus: the hidden switch and who has Plus.

PLUS_MODE (an Azure app setting) controls Plus across the site:
  unset or "off"  Plus is hidden. No Plus features run and nothing mentions Plus.
  "test"          Only members who have Plus see Plus features, with no
                  "coming soon" note for anyone else. Use this to try Plus
                  privately before launch.
  "on"            Plus features run for members who have Plus, and other
                  members see a short note about Plus.

The site owner (OWNER_EMAIL) always has Plus while the mode is "test" or
"on", so the owner can try every feature before anyone pays. Paid Plus
memberships come later, through a payment company; this file never sees
card details.
"""

import os

OFF, TEST, ON = "off", "test", "on"


def mode(setting=None):
    value = (os.environ.get("PLUS_MODE", "") if setting is None else setting).strip().lower()
    return value if value in (TEST, ON) else OFF


def plan_active(plan, now):
    """True when a member_plans row (as a dict) gives Plus right now."""
    if not plan or plan.get("status") != "active":
        return False
    ends = plan.get("ends_at") or 0
    return ends == 0 or ends > now


def has_plus(plan, now, is_owner=False, setting=None):
    """Whether a member gets Plus features right now."""
    if mode(setting) == OFF:
        return False
    return bool(is_owner) or plan_active(plan, now)


def show_plus_note(setting=None):
    """Whether members without Plus see a note about it."""
    return mode(setting) == ON
