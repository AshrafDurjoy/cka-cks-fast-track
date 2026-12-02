#!/usr/bin/env python3
"""
Unit tests for svc_endpoint_analyzer.py

Tests first, following project conventions.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import svc_endpoint_analyzer as m


class TestSelectorMatching(unittest.TestCase):
    """Tests for selector matching logic."""

    def test_selector_matches_pod(self):
        """Service selector matches pod labels."""
        service = {
            "metadata": {"name": "web-svc", "namespace": "default"},
            "spec": {"selector": {"app": "web"}},
        }
        pod = {
            "metadata": {"name": "web-1", "namespace": "default", "labels": {"app": "web", "version": "v1"}},
        }
        self.assertTrue(m.selector_matches_pod(service, pod))

    def test_selector_no_match(self):
        """Service selector does not match pod."""
        service = {
            "metadata": {"name": "web-svc", "namespace": "default"},
            "spec": {"selector": {"app": "web"}},
        }
        pod = {
            "metadata": {"name": "api-1", "namespace": "default", "labels": {"app": "api"}},
        }
        self.assertFalse(m.selector_matches_pod(service, pod))

    def test_different_namespace_no_match(self):
        """Service in different namespace does not match."""
        service = {
            "metadata": {"name": "web-svc", "namespace": "prod"},
            "spec": {"selector": {"app": "web"}},
        }
        pod = {
            "metadata": {"name": "web-1", "namespace": "default", "labels": {"app": "web"}},
        }
        self.assertFalse(m.selector_matches_pod(service, pod))

    def test_no_selector_matches_none(self):
        """Service without selector matches nothing (headless external)."""
        service = {
            "metadata": {"name": "external", "namespace": "default"},
            "spec": {},  # No selector
        }
        pod = {
            "metadata": {"name": "any", "namespace": "default", "labels": {"app": "any"}},
        }
        self.assertFalse(m.selector_matches_pod(service, pod))


class TestEndpointAnalysis(unittest.TestCase):
    """Tests for endpoint analysis."""

    def test_no_endpoints_detected(self):
        """Detect service with no endpoints."""
        service = {
            "metadata": {"name": "web-svc", "namespace": "default"},
            "spec": {"selector": {"app": "web"}, "ports": [{"port": 80}]},
        }
        pods = [
            {"metadata": {"name": "api-1", "namespace": "default", "labels": {"app": "api"}}},
        ]
        result = m.analyze_endpoints(service, pods)
        self.assertEqual(result["matching_pods"], 0)
        self.assertTrue(result["has_issue"])

    def test_endpoints_found(self):
        """Detect service with endpoints."""
        service = {
            "metadata": {"name": "web-svc", "namespace": "default"},
            "spec": {"selector": {"app": "web"}, "ports": [{"port": 80}]},
        }
        pods = [
            {
                "metadata": {"name": "web-1", "namespace": "default", "labels": {"app": "web"}},
                "status": {"phase": "Running", "conditions": [{"type": "Ready", "status": "True"}]},
            },
        ]
        result = m.analyze_endpoints(service, pods)
        self.assertEqual(result["matching_pods"], 1)
        self.assertFalse(result["has_issue"])


class TestReadinessCheck(unittest.TestCase):
    """Tests for pod readiness checks."""

    def test_pod_ready(self):
        """Detect ready pod."""
        pod = {
            "status": {
                "phase": "Running",
                "conditions": [{"type": "Ready", "status": "True"}],
            }
        }
        self.assertTrue(m.is_pod_ready(pod))

    def test_pod_not_ready(self):
        """Detect not-ready pod."""
        pod = {
            "status": {
                "phase": "Running",
                "conditions": [{"type": "Ready", "status": "False"}],
            }
        }
        self.assertFalse(m.is_pod_ready(pod))

    def test_pod_no_conditions(self):
        """Pod without conditions is not ready."""
        pod = {"status": {"phase": "Pending"}}
        self.assertFalse(m.is_pod_ready(pod))


class TestPortMatching(unittest.TestCase):
    """Tests for port matching."""

    def test_targetPort_matches_containerPort(self):
        """Service targetPort matches container port."""
        service = {
            "spec": {
                "ports": [{"port": 80, "targetPort": 8080}],
            }
        }
        pod = {
            "spec": {
                "containers": [
                    {"name": "app", "ports": [{"containerPort": 8080}]}
                ]
            }
        }
        result = m.check_port_match(service, pod)
        self.assertTrue(result["ports_match"])

    def test_targetPort_mismatch(self):
        """Service targetPort does not match container port."""
        service = {
            "spec": {
                "ports": [{"port": 80, "targetPort": 8080}],
            }
        }
        pod = {
            "spec": {
                "containers": [
                    {"name": "app", "ports": [{"containerPort": 3000}]}
                ]
            }
        }
        result = m.check_port_match(service, pod)
        self.assertFalse(result["ports_match"])

    def test_named_port(self):
        """Service targetPort by name matches."""
        service = {
            "spec": {
                "ports": [{"port": 80, "targetPort": "http"}],
            }
        }
        pod = {
            "spec": {
                "containers": [
                    {"name": "app", "ports": [{"containerPort": 8080, "name": "http"}]}
                ]
            }
        }
        result = m.check_port_match(service, pod)
        self.assertTrue(result["ports_match"])


class TestDiagnosis(unittest.TestCase):
    """Tests for issue diagnosis."""

    def test_diagnose_selector_mismatch(self):
        """Diagnose selector mismatch."""
        service = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {"selector": {"app": "web"}},
        }
        pods = [
            {"metadata": {"name": "web-1", "namespace": "default", "labels": {"app": "Web"}}},  # Wrong case
        ]
        diagnosis = m.diagnose_service(service, pods)
        self.assertEqual(diagnosis["issue"], "selector_mismatch")

    def test_diagnose_no_ready_pods(self):
        """Diagnose no ready pods."""
        service = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {"selector": {"app": "web"}},
        }
        pods = [
            {
                "metadata": {"name": "web-1", "namespace": "default", "labels": {"app": "web"}},
                "status": {"phase": "Running", "conditions": [{"type": "Ready", "status": "False"}]},
            },
        ]
        diagnosis = m.diagnose_service(service, pods)
        self.assertEqual(diagnosis["issue"], "no_ready_pods")

    def test_diagnose_port_mismatch(self):
        """Diagnose port mismatch."""
        service = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {
                "selector": {"app": "web"},
                "ports": [{"port": 80, "targetPort": 8080}],
            },
        }
        pods = [
            {
                "metadata": {"name": "web-1", "namespace": "default", "labels": {"app": "web"}},
                "status": {"phase": "Running", "conditions": [{"type": "Ready", "status": "True"}]},
                "spec": {"containers": [{"name": "app", "ports": [{"containerPort": 3000}]}]},
            },
        ]
        diagnosis = m.diagnose_service(service, pods)
        self.assertEqual(diagnosis["issue"], "port_mismatch")


class TestRecommendations(unittest.TestCase):
    """Tests for fix recommendations."""

    def test_recommend_fix_selector(self):
        """Recommend fixing selector."""
        diagnosis = {"issue": "selector_mismatch", "selector": {"app": "web"}}
        recs = m.get_recommendations(diagnosis)
        self.assertTrue(any("selector" in r.lower() or "label" in r.lower() for r in recs))

    def test_recommend_fix_readiness(self):
        """Recommend fixing readiness."""
        diagnosis = {"issue": "no_ready_pods"}
        recs = m.get_recommendations(diagnosis)
        self.assertTrue(any("ready" in r.lower() or "readiness" in r.lower() for r in recs))

    def test_recommend_fix_port(self):
        """Recommend fixing port."""
        diagnosis = {"issue": "port_mismatch"}
        recs = m.get_recommendations(diagnosis)
        self.assertTrue(any("port" in r.lower() for r in recs))


class TestAnalyzeService(unittest.TestCase):
    """Tests for the main analyze function."""

    def test_analyze_returns_result(self):
        """analyze_service returns diagnosis."""
        service = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {"selector": {"app": "web"}, "ports": [{"port": 80}]},
        }
        pods = []
        result = m.analyze_service(service, pods)
        self.assertIn("issue", result)
        self.assertIn("recommendations", result)


if __name__ == "__main__":
    unittest.main()
