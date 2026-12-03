"""Exercise the downloadable reader with fictional inputs only."""

import copy
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

STARTER = Path(__file__).resolve().parents[1] / "starter"
spec = importlib.util.spec_from_file_location("analysis", STARTER / "analysis.py")
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


class StarterTests(unittest.TestCase):
    def setUp(self):
        self.events = json.loads((STARTER / "fictional-nba.json").read_text())
        self.book = self.events[0]["bookmakers"][0]
        self.outcomes = self.book["markets"][0]["outcomes"]

    def test_fixture_cli_reports_only_classification(self):
        run = subprocess.run([sys.executable, str(STARTER / "analysis.py"),
                              str(STARTER / "fictional-nba.json")], capture_output=True, text=True, check=True)
        self.assertEqual((run.stdout, run.stderr), ("ready\n", ""))

    def test_empty(self):
        self.assertEqual(analysis.classify([]), "empty")

    def test_split_bookmakers(self):
        other = copy.deepcopy(self.book)
        other["key"] = "second_book"
        del other["markets"][0]["outcomes"][0]
        self.outcomes.pop()
        self.events[0]["bookmakers"].append(other)
        self.assertEqual(analysis.classify(self.events), "incomplete")

    def test_unusable_american_prices(self):
        for price in (None, True, 0, 1.4, float("nan"), float("inf")):
            self.outcomes[0]["price"] = price
            self.assertEqual(analysis.classify(self.events), "incomplete")

    def test_duplicate_team(self):
        self.outcomes[1]["name"] = self.outcomes[0]["name"]
        self.assertEqual(analysis.classify(self.events), "incomplete")

    def test_wrong_sport(self):
        self.events[0]["sport_key"] = "baseball_mlb"
        with self.assertRaises(ValueError):
            analysis.classify(self.events)
