#!/usr/bin/env python3
"""Unit tests for Kubelet troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import kubelet_troubleshooter as m


class TestKubeletStatus(unittest.TestCase):
    """Test kubelet status parsing."""

    def test_running_status(self):
        """Detect running kubelet."""
        output = "Active: active (running)"
        result = m.parse_systemctl_status(output)
        self.assertEqual(result["status"], "running")

    def test_stopped_status(self):
        """Detect stopped kubelet."""
        output = "Active: inactive (dead)"
        result = m.parse_systemctl_status(output)
        self.assertEqual(result["status"], "stopped")

    def test_failed_status(self):
        """Detect failed kubelet."""
        output = "Active: failed"
        result = m.parse_systemctl_status(output)
        self.assertEqual(result["status"], "failed")


class TestErrorDiagnosis(unittest.TestCase):
    """Test error diagnosis."""

    def test_cert_error(self):
        """Diagnose certificate error."""
        error = "x509: certificate has expired"
        diag = m.diagnose_kubelet_error(error)
        self.assertEqual(diag["issue"], "certificate_expired")

    def test_api_connection(self):
        """Diagnose API server connection error."""
        error = "Failed to connect to API server"
        diag = m.diagnose_kubelet_error(error)
        self.assertEqual(diag["issue"], "api_connection")

    def test_config_error(self):
        """Diagnose config error."""
        error = "failed to load kubelet config"
        diag = m.diagnose_kubelet_error(error)
        self.assertEqual(diag["issue"], "config_error")

    def test_cni_error(self):
        """Diagnose CNI error."""
        error = "cni plugin not initialized"
        diag = m.diagnose_kubelet_error(error)
        self.assertEqual(diag["issue"], "cni_error")


class TestConfigPaths(unittest.TestCase):
    """Test config path resolution."""

    def test_kubelet_config(self):
        """Kubelet config path."""
        path = m.get_config_path("config")
        self.assertIn("kubelet", path.lower())

    def test_kubeconfig(self):
        """Kubeconfig path."""
        path = m.get_config_path("kubeconfig")
        self.assertIn("kubelet.conf", path)


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_cert_recommendations(self):
        """Recommendations for cert error."""
        diag = {"issue": "certificate_expired"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("cert" in r.lower() for r in recs))

    def test_api_recommendations(self):
        """Recommendations for API error."""
        diag = {"issue": "api_connection"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("api" in r.lower() or "network" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
