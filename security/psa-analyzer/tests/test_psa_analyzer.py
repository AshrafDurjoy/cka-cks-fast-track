#!/usr/bin/env python3
"""Unit tests for Pod Security Admission analyzer."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import psa_analyzer as m

class TestPSALevels(unittest.TestCase):
    def test_levels(self): self.assertIn("restricted", m.PSA_LEVELS)
    def test_modes(self): self.assertIn("enforce", m.PSA_MODES)

class TestPSAViolation(unittest.TestCase):
    def test_privileged(self):
        d = m.check_psa_violation({"securityContext": {"privileged": True}}, "restricted")
        self.assertFalse(d["compliant"])
    def test_runasroot(self):
        d = m.check_psa_violation({"securityContext": {"runAsUser": 0}}, "restricted")
        self.assertFalse(d["compliant"])

class TestRecommendations(unittest.TestCase):
    def test_violation_recs(self):
        recs = m.get_recommendations({"issue": "privileged_violation"})
        self.assertTrue(any("privileged" in r.lower() for r in recs))

if __name__ == "__main__": unittest.main()
