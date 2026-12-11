import json
import subprocess
import sys
import unittest
from pathlib import Path

from examples.moneyline_replay import HEADER, render, scenarios
from starter.analysis import classify


ROOT = Path(__file__).resolve().parents[1]


class ReplayTests(unittest.TestCase):
    def exported(self, option, case):
        return subprocess.check_output(
            [sys.executable, "-m", "examples.moneyline_replay", option, case], cwd=ROOT
        )

    def test_documented_table_matches_both_implementations(self):
        guide = (ROOT / "docs" / "nba-moneyline-csv.md").read_text()
        table = guide[guide.index(HEADER):].split("\n\n", 1)[0]
        self.assertEqual(render(scenarios()), table)
        self.assertEqual(len(table.splitlines()), 7)

    def test_same_csv_different_market_membership(self):
        self.assertEqual(self.exported("--csv", "paired"), self.exported("--csv", "split-markets"))
        paired = json.loads(self.exported("--json", "paired"))
        separate = json.loads(self.exported("--json", "split-markets"))
        self.assertEqual((classify(paired), classify(separate)), ("ready", "incomplete"))
