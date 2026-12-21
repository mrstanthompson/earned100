"""Checks the request the site sends to Resend.

Run with:  python -m unittest discover tests
"""

import contextlib
import io
import json
import unittest
import urllib.error
from unittest import mock

from app import mailer


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class ResendRequestTests(unittest.TestCase):

    def test_sends_a_user_agent_and_json(self):
        seen = {}

        def fake_urlopen(request, timeout=0):
            seen["request"] = request
            return FakeResponse()

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            ok = mailer.send_via_resend("member@example.com", mailer.build_signin_email("https://x"), "key123")
        self.assertTrue(ok)
        req = seen["request"]
        self.assertEqual(req.get_header("User-agent"), mailer.USER_AGENT)
        self.assertNotIn("Python-urllib", req.get_header("User-agent"))
        self.assertEqual(req.get_header("Authorization"), "Bearer key123")
        body = json.loads(req.data)
        self.assertEqual(body["to"], ["member@example.com"])
        self.assertEqual(body["from"], mailer.DEFAULT_FROM)

    def test_refusal_logs_reason_without_the_address(self):
        error_body = json.dumps({"name": "validation_error",
                                 "message": "The member@example.com address is not allowed"}).encode()

        def fake_urlopen(request, timeout=0):
            raise urllib.error.HTTPError(mailer.RESEND_URL, 403, "Forbidden", {}, io.BytesIO(error_body))

        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", fake_urlopen), contextlib.redirect_stdout(out):
            ok = mailer.send_via_resend("member@example.com", mailer.build_signin_email("https://x"), "key")
        self.assertFalse(ok)
        logged = out.getvalue()
        self.assertIn("HTTP 403", logged)
        self.assertIn("validation_error", logged)
        self.assertNotIn("member@example.com", logged)

    def test_refusal_with_plain_reason_is_logged(self):
        error_body = json.dumps({"name": "validation_error", "message": "The domain is not verified."}).encode()

        def fake_urlopen(request, timeout=0):
            raise urllib.error.HTTPError(mailer.RESEND_URL, 403, "Forbidden", {}, io.BytesIO(error_body))

        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", fake_urlopen), contextlib.redirect_stdout(out):
            mailer.send_via_resend("a@b.com", mailer.build_signin_email("https://x"), "key")
        self.assertIn("The domain is not verified.", out.getvalue())


if __name__ == "__main__":
    unittest.main()
