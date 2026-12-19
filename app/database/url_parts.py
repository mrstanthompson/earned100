"""Split a database address into parts without the password breaking it.

A password typed straight into DATABASE_URL can hold characters such as
@ # ? / or % that a normal address parser misreads, which shows up as
"password authentication failed". This splits on the LAST @ and the
FIRST : after the user name, so the password is taken exactly as typed.
No dependencies, so it can be tested on its own.
"""


def split_database_url(url):
    """Return a dict of drivername, username, password, host, port,
    database and query (a dict), or None if the address has no user part."""
    if not url or "://" not in url:
        return None
    scheme, rest = url.split("://", 1)
    if "@" not in rest:
        return None
    userinfo, hostpart = rest.rsplit("@", 1)
    if ":" in userinfo:
        username, password = userinfo.split(":", 1)
    else:
        username, password = userinfo, None

    query = {}
    if "?" in hostpart:
        hostpart, qs = hostpart.split("?", 1)
        for pair in qs.split("&"):
            if pair:
                key, _, value = pair.partition("=")
                query[key] = value

    database = None
    if "/" in hostpart:
        hostpart, database = hostpart.split("/", 1)

    port = None
    if ":" in hostpart:
        hostpart, port_text = hostpart.rsplit(":", 1)
        port = int(port_text) if port_text.isdigit() else None

    return {
        "drivername": scheme,
        "username": username.strip(),
        "password": password,
        "host": hostpart.strip(),
        "port": port,
        "database": database or None,
        "query": query,
    }
