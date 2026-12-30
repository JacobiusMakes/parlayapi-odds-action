"""Run the private NBA example offline with synthetic credentials and data."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "credit-reserve"
spec = importlib.util.spec_from_file_location("reserve", EXAMPLE / "reserve.py")
reserve = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reserve)
PRIVATE = {"private": True, "visibility": "private", "full_name": "fictional/runner"}


class CreditReserve(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.output = Path(self.tmp.name) / "result"
        self.env = dict(GITHUB_SERVER_URL="https://github.com", GITHUB_REPOSITORY="fictional/runner",
                        GH_TOKEN="fixture_token", PARLAY_API_KEY="fixture_key", GITHUB_OUTPUT=str(self.output))

    def simulate(self, replies, expected=None):
        self.calls.clear()
        self.output.unlink(missing_ok=True)
        stream = io.StringIO()
        with patch.dict(os.environ, self.env, clear=True), patch.object(
            reserve.http.client, "HTTPSConnection"
        ) as conn, contextlib.redirect_stdout(stream):
            def request(method, path, headers):
                self.calls.append((conn.call_args.args[0], method, path, headers))
            def answer():
                status, body, extra = replies[len(self.calls) - 1]
                if isinstance(body, Exception):
                    raise body
                data = body if isinstance(body, bytes) else json.dumps(body).encode()
                response = conn.return_value.getresponse.return_value
                response.status = status
                response.length = len(data) + extra
                response.read.return_value = data
                return response
            conn.return_value.request.side_effect = request
            conn.return_value.getresponse.side_effect = answer
            if expected is None:
                with self.assertRaises(SystemExit) as error:
                    reserve.main(["--check"])
                self.assertTrue(str(error.exception).startswith("Check failed."))
                self.assertFalse(self.output.exists())
            else:
                reserve.main(["--check"])
                self.assertEqual(self.output.read_text(), "decision=" + expected + "\n")
            self.assertEqual(conn.return_value.close.call_count, len(self.calls))
        self.assertNotRegex(stream.getvalue(), r"fixture|@|[0-9]")
        self.assertEqual(len(self.calls), len(replies))

    def test_offline_by_default(self):
        with patch.object(reserve.http.client, "HTTPSConnection") as conn, contextlib.redirect_stdout(io.StringIO()) as out:
            reserve.main([])
            conn.assert_not_called()
            self.assertEqual(out.getvalue(), "Fictional balance 199 -> skip\nFictional balance 200 -> skip\nFictional balance 201 -> fetch\n")

    def test_boundary_and_credential_scope(self):
        for left, expected in ((0, "skip"), (199, "skip"), (200, "skip"), (201, "fetch")):
            self.simulate([(200, PRIVATE, 0), (200, {"credits_remaining": left, "email": "fixture@example.invalid"}, 0)], expected)
            a, b = self.calls
            self.assertEqual(a[:3], ("api.github.com", "GET", "/repos/fictional/runner"))
            self.assertEqual(b[:3], ("parlay-api.com", "GET", "/v1/usage"))
            self.assertNotIn("X-API-Key", a[3])
            self.assertNotIn("Authorization", b[3])
            self.assertEqual(b[3]["X-API-Key"], "fixture_key")

    def test_privacy_first(self):
        for fields in ({"visibility":"internal"}, {"private":False}, {"full_name":"other/repo"}, {"private":1}):
            self.simulate([(200, {**PRIVATE, **fields}, 0)])
        self.simulate([(403, {}, 0)])
        self.env["PARLAY_API_KEY"] = ""
        self.simulate([])

    def test_unknown_balance_never_fetches(self):
        for body in ({}, [], b'{"credits_remaining":201,"credits_remaining":500}', b'{', TimeoutError("fixture_key"),
                     *({"credits_remaining": x} for x in [None, True, -1, 201.5, "201"])):
            self.simulate([(200, PRIVATE, 0), (200, body, 0)])
        for status, extra in ((200, 5), (302, 0), (403, 0), (429, 0), (500, 0)):
            self.simulate([(200, PRIVATE, 0), (status, {"credits_remaining": 201}, extra)])

    def test_only_one_gated_manual_request(self):
        workflow = (EXAMPLE / "private-nba.yml").read_text()
        self.assertIn("on:\n  workflow_dispatch:\n\npermissions:", workflow)
        self.assertEqual(workflow.count("uses: JacobiusMakes/"), 1)
        self.assertIn("if: steps.budget.outputs.decision == 'fetch'\n        id: odds", workflow)
        self.assertIn("markets: h2h\n          regions: us\n", workflow)
        self.assertIn("if: steps.odds.outcome == 'success' && steps.odds.outputs.file != ''", workflow)
        self.assertEqual(reserve.COST, 1)
