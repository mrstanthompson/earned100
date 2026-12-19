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

# A short connect timeout so a missing database can't stall the site.
engine = create_engine(DATABASE_URL, connect_args={"connect_timeout": 10})

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
