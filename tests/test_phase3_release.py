"""Offline checks for the published Phase III research package."""
import csv
import subprocess
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PHASE = BASE / "phase3"


class PhaseThreeRelease(unittest.TestCase):
    def test_compiled_paper_and_frozen_outputs(self):
        self.assertTrue((PHASE/"synthesis/phase_iii_paper.pdf").read_bytes().startswith(b"%PDF-"))
        run = subprocess.run([sys.executable, str(PHASE/"econometrics/verify_release.py")],
                             cwd=BASE, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_only_fiscal_reserve_scored_and_no_rule_accepted(self):
        with (PHASE/"synthesis/registry.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 12)
        self.assertEqual([r["id"] for r in rows if r["reserve_scored"] == "true"], ["B3"])
        self.assertTrue(all(r["decision"].startswith(("rejected", "ineligible")) for r in rows))
