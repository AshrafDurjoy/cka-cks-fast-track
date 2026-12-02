#!/usr/bin/env python3
"""Unit tests for CoreDNS troubleshooter."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import coredns_troubleshooter as m


class TestCoreDNSConfig(unittest.TestCase):
    """Test CoreDNS config parsing."""

    def test_service_ip(self):
        """Get CoreDNS service IP."""
        ip = m.get_coredns_service_ip()
        self.assertIn("10.96.0.10", ip)

    def test_configmap_name(self):
        """Get CoreDNS configmap name."""
        name = m.get_coredns_configmap()
        self.assertEqual(name, "coredns")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_pods_not_ready(self):
        """Diagnose pods not ready."""
        diag = m.diagnose_coredns_issue("coredns pods not ready")
        self.assertEqual(diag["issue"], "pods_not_ready")

    def test_service_missing(self):
        """Diagnose service missing."""
        diag = m.diagnose_coredns_issue("kube-dns service not found")
        self.assertEqual(diag["issue"], "service_missing")

    def test_config_error(self):
        """Diagnose config error."""
        diag = m.diagnose_coredns_issue("corefile error")
        self.assertEqual(diag["issue"], "config_error")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_pods_recommendations(self):
        """Recommendations for pods not ready."""
        diag = {"issue": "pods_not_ready"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("coredns" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
