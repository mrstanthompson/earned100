"""Owner-only access for the pages that read or change saved data.

Set the ADMIN_API_KEY environment variable to a long random value, then
send it in the X-Admin-Key header to use those pages, for example:

    curl -H "X-Admin-Key: $ADMIN_API_KEY" https://earned100.com/goals/1

If ADMIN_API_KEY isn't set, those pages are switched off for everyone.
The public pages (home, assessment, results, privacy) never need a key.
"""

import hmac
import os


def is_admin(provided, expected):
    """True only when a key is configured and the provided key matches it."""
    if not expected or not provided:
        return False
    return hmac.compare_digest(provided.encode(), expected.encode())


def require_admin_dependency():
    # Imported here so app.security can be tested without FastAPI installed.
    from fastapi import Header, HTTPException

    def require_admin(x_admin_key: str = Header(default="")):
        if not is_admin(x_admin_key, os.environ.get("ADMIN_API_KEY", "")):
            # 404 rather than 403, so the page's existence isn't advertised.
            raise HTTPException(status_code=404, detail="Not Found")

    return require_admin
