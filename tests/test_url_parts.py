"""Tests for reading DATABASE_URL when the password has symbols."""

import unittest

from app.database.url_parts import split_database_url

BASE = "postgresql+psycopg2://mrstan:{pw}@earned100-db.postgres.database.azure.com:5432/postgres?sslmode=require"


class SplitUrlTests(unittest.TestCase):

    def test_plain_password(self):
        p = split_database_url(BASE.format(pw="Abc123xyz"))
        self.assertEqual(p["username"], "mrstan")
        self.assertEqual(p["password"], "Abc123xyz")
        self.assertEqual(p["host"], "earned100-db.postgres.database.azure.com")
        self.assertEqual(p["port"], 5432)
        self.assertEqual(p["database"], "postgres")
        self.assertEqual(p["query"], {"sslmode": "require"})
        self.assertEqual(p["drivername"], "postgresql+psycopg2")

    def test_password_with_symbols_is_kept_exactly(self):
        for pw in ["Pa@ss#1!", "a/b?c:d", "100%sure", "x@y@z"]:
            p = split_database_url(BASE.format(pw=pw))
            self.assertEqual(p["password"], pw, pw)
            self.assertEqual(p["host"], "earned100-db.postgres.database.azure.com")

    def test_address_without_user_is_left_alone(self):
        self.assertIsNone(split_database_url("postgresql+psycopg2://localhost/earned100"))
        self.assertIsNone(split_database_url(""))

    def test_old_local_style_still_works(self):
        p = split_database_url("postgresql+psycopg2://earned100:pw@localhost/earned100")
        self.assertEqual((p["host"], p["port"], p["database"]), ("localhost", None, "earned100"))


if __name__ == "__main__":
    unittest.main()
