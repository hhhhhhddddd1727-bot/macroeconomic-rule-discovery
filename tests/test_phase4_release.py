"""Check the immutable Phase IV aggregates without provider data."""
import hashlib
import json
from pathlib import Path
import unittest

D = Path(__file__).resolve().parents[1] / "phase4"

class PhaseFourRelease(unittest.TestCase):
    def test_lock_and_paper(self):
        self.assertEqual(hashlib.sha256((D/"LOCK.md").read_bytes()).hexdigest(),
                         (D/"LOCK.sha256").read_text().split()[0])
        self.assertTrue((D/"manuscript/phase_iv_paper.pdf").read_bytes().startswith(b"%PDF-"))

    def test_unresolved_mechanisms_and_replay(self):
        p=json.loads((D/"results/usmpd_mechanisms.json").read_text())
        for key,n in (("historical",23),("transfer",16)):
            self.assertEqual(p[key]["n"],n)
            self.assertFalse(p[key]["qualifies"])
            self.assertTrue(all(lo<0<hi for lo,hi in p[key]["block_ci"].values()))
        r=json.loads((D/"independent/comparison.json").read_text())
        self.assertEqual(r["deterministic_failures"],[])
