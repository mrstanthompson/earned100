import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# The database address, including its password, comes from the
# DATABASE_URL environment variable so it never lives in the code.
# Example (set it in your shell or a .env file that git ignores):
#   export DATABASE_URL="postgresql+psycopg2://earned100:YOUR_PASSWORD@localhost/earned100"
# Without it, the app still starts; only the pages that use the database fail.
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://earned100@localhost/earned100",
)


def _engine_url(raw):
    """Build the address from its parts so a password with symbols
    (@ # ? / %) is passed through exactly as typed."""
    from sqlalchemy.engine import URL
    from app.database.url_parts import split_database_url

    parts = split_database_url(raw)
    if not parts:
        return raw
    return URL.create(
        drivername=parts["drivername"],
        username=parts["username"],
        password=parts["password"],
        host=parts["host"],
        port=parts["port"],
        database=parts["database"],
        query=parts["query"],
    )


# A short connect timeout so a missing database can't stall the site.
engine = create_engine(_engine_url(DATABASE_URL), connect_args={"connect_timeout": 10})

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
