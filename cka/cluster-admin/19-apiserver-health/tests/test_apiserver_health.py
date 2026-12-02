#!/usr/bin/env python3
"""Unit tests for API Server health checker."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import apiserver_health as m


class TestHealthEndpoints(unittest.TestCase):
    """Test health endpoint parsing."""

    def test_livez_endpoint(self):
        """Get livez endpoint path."""
        path = m.get_health_endpoint("livez")
        self.assertEqual(path, "/livez")

    def test_readyz_endpoint(self):
        """Get readyz endpoint path."""
        path = m.get_health_endpoint("readyz")
        self.assertEqual(path, "/readyz")

    def test_healthz_endpoint(self):
        """Get healthz endpoint path."""
        path = m.get_health_endpoint("healthz")
        self.assertEqual(path, "/healthz")


class TestHealthStatus(unittest.TestCase):
    """Test health status parsing."""

    def test_ok_status(self):
        """Parse OK status."""
        result = m.parse_health_response(200, "ok")
        self.assertEqual(result["status"], "healthy")

    def test_unhealthy_status(self):
        """Parse unhealthy status."""
        result = m.parse_health_response(500, "internal error")
        self.assertEqual(result["status"], "unhealthy")

    def test_verbose_response(self):
        """Parse verbose response with checks."""
        body = "[+]ping ok\n[+]log ok\n[-]etcd failed: connection refused"
        result = m.parse_health_response(500, body)
        self.assertEqual(result["status"], "unhealthy")
        self.assertIn("etcd", result.get("failed_checks", []))


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_etcd_failure(self):
        """Diagnose etcd connection failure."""
        checks = {"failed_checks": ["etcd"]}
        diag = m.diagnose_health_failure(checks)
        self.assertEqual(diag["issue"], "etcd_unavailable")

    def test_diagnose_watch_cache(self):
        """Diagnose watch cache not ready."""
        checks = {"failed_checks": ["informer-sync"]}
        diag = m.diagnose_health_failure(checks)
        self.assertEqual(diag["issue"], "watch_cache_initializing")

    def test_diagnose_shutdown(self):
        """Diagnose graceful shutdown."""
        checks = {"failed_checks": ["shutdown"]}
        diag = m.diagnose_health_failure(checks)
        self.assertEqual(diag["issue"], "graceful_shutdown")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_etcd_recommendations(self):
        """Recommendations for etcd failure."""
        diag = {"issue": "etcd_unavailable"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("etcd" in r.lower() for r in recs))

    def test_startup_recommendations(self):
        """Recommendations for startup."""
        diag = {"issue": "watch_cache_initializing"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("wait" in r.lower() or "startup" in r.lower() for r in recs))


class TestHealthCheckUrl(unittest.TestCase):
    """Test health check URL construction."""

    def test_default_url(self):
        """Default health check URL."""
        url = m.build_health_url()
        self.assertIn("6443", url)
        self.assertIn("livez", url)

    def test_custom_endpoint(self):
        """Custom endpoint URL."""
        url = m.build_health_url(endpoint="readyz")
        self.assertIn("readyz", url)

    def test_verbose_url(self):
        """Verbose parameter URL."""
        url = m.build_health_url(verbose=True)
        self.assertIn("verbose", url)


if __name__ == "__main__":
    unittest.main()
