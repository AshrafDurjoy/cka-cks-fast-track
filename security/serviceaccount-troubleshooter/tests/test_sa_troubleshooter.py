#!/usr/bin/env python3
"""Unit tests for ServiceAccount troubleshooter."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import sa_troubleshooter as m

class TestSADetection(unittest.TestCase):
    def test_default_sa(self): self.assertEqual(m.get_default_sa(), "default")
    def test_token_path(self): self.assertIn("serviceaccount", m.get_token_path())

class TestDiagnosis(unittest.TestCase):
    def test_not_found(self):
        d = m.diagnose_sa_issue("serviceaccount not found")
        self.assertEqual(d["issue"], "not_found")
    def test_forbidden(self):
        d = m.diagnose_sa_issue("forbidden")
        self.assertEqual(d["issue"], "rbac_denied")

class TestRecommendations(unittest.TestCase):
    def test_not_found_recs(self):
        recs = m.get_recommendations({"issue": "not_found"})
        self.assertTrue(any("serviceaccount" in r.lower() for r in recs))

if __name__ == "__main__": unittest.main()
