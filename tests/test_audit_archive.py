"""Checks exact archive links and summary coherence without raw provider files."""
import hashlib
import json
import subprocess
import unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1]
A = R / "verification" / "v0.2.0"
PIN = "ba8fc4830d88b2b956edf9c77605ab93212e6db0"

def original_bytes(name):
    return subprocess.check_output(["git", "-C", str(R), "show", PIN + ":" + name])

class AuditArchive(unittest.TestCase):
    def test_pinned_report_matches_preserved_copy(self):
        a = json.loads((A / "coordinator/reproduction_summary.json").read_text())
        self.assertEqual(a["audited_commit"], "ba8fc4830d88b2b956edf9c77605ab93212e6db0")
        self.assertEqual(hashlib.sha256(original_bytes("paper/research-paper.pdf")).hexdigest(), a["audited_pdf_sha256"])
        self.assertFalse(a["public_release_modified"])

    def test_audit_retains_negative_result(self):
        a = json.loads((A / "coordinator/reproduction_summary.json").read_text())
        d = json.loads(original_bytes("followup/phase2-vintage-d/results.json"))
        r = json.loads((A / "coordinator/results/python_replay_comparison.json").read_text())
        self.assertEqual(sum(x["numeric_records"] for x in r["results"].values()), a["python_numeric_keys_compared"])
        self.assertEqual(a["d_scored_origins"], d["n"]["all"])
        self.assertAlmostEqual(a["d_mae_pp"], d["metrics_pp"]["all"]["D"]["mae"])
        self.assertAlmostEqual(a["no_change_mae_pp"], d["metrics_pp"]["all"]["no_change"]["mae"])
        self.assertFalse(a["d_accepted"])
        self.assertGreater(a["d_mae_pp"], a["no_change_mae_pp"])
