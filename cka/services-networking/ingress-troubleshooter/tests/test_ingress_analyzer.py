#!/usr/bin/env python3
"""Unit tests for Ingress troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import ingress_analyzer as m


class TestIngressValidation(unittest.TestCase):
    """Test ingress validation."""

    def test_valid_ingress(self):
        """Valid ingress passes validation."""
        ingress = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {
                "rules": [{
                    "host": "example.com",
                    "http": {
                        "paths": [{
                            "path": "/",
                            "pathType": "Prefix",
                            "backend": {
                                "service": {"name": "web-svc", "port": {"number": 80}}
                            }
                        }]
                    }
                }]
            }
        }
        issues = m.validate_ingress(ingress)
        self.assertEqual(len(issues), 0)

    def test_no_rules(self):
        """Ingress without rules is flagged."""
        ingress = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {}
        }
        issues = m.validate_ingress(ingress)
        self.assertTrue(any("no rules" in i.lower() for i in issues))

    def test_no_backend(self):
        """Path without backend is flagged."""
        ingress = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {
                "rules": [{
                    "host": "example.com",
                    "http": {
                        "paths": [{
                            "path": "/",
                            "pathType": "Prefix"
                        }]
                    }
                }]
            }
        }
        issues = m.validate_ingress(ingress)
        self.assertTrue(any("backend" in i.lower() for i in issues))

    def test_no_host(self):
        """Rule without host uses default (not an issue)."""
        ingress = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {
                "rules": [{
                    "http": {
                        "paths": [{
                            "path": "/",
                            "pathType": "Prefix",
                            "backend": {
                                "service": {"name": "web-svc", "port": {"number": 80}}
                            }
                        }]
                    }
                }]
            }
        }
        issues = m.validate_ingress(ingress)
        # No host is valid - catches all hosts
        self.assertEqual(len(issues), 0)


class TestBackendCheck(unittest.TestCase):
    """Test backend service validation."""

    def test_backend_exists(self):
        """Backend service exists."""
        ingress = {
            "metadata": {"namespace": "default"},
            "spec": {
                "rules": [{
                    "http": {
                        "paths": [{
                            "backend": {
                                "service": {"name": "web-svc", "port": {"number": 80}}
                            }
                        }]
                    }
                }]
            }
        }
        services = [{
            "metadata": {"name": "web-svc", "namespace": "default"},
            "spec": {"ports": [{"port": 80}]}
        }]
        issues = m.check_backend_services(ingress, services)
        self.assertEqual(len(issues), 0)

    def test_backend_missing(self):
        """Missing backend service is flagged."""
        ingress = {
            "metadata": {"namespace": "default"},
            "spec": {
                "rules": [{
                    "http": {
                        "paths": [{
                            "backend": {
                                "service": {"name": "web-svc", "port": {"number": 80}}
                            }
                        }]
                    }
                }]
            }
        }
        services = []
        issues = m.check_backend_services(ingress, services)
        self.assertTrue(any("not found" in i.lower() for i in issues))

    def test_port_mismatch(self):
        """Port mismatch is flagged."""
        ingress = {
            "metadata": {"namespace": "default"},
            "spec": {
                "rules": [{
                    "http": {
                        "paths": [{
                            "backend": {
                                "service": {"name": "web-svc", "port": {"number": 8080}}
                            }
                        }]
                    }
                }]
            }
        }
        services = [{
            "metadata": {"name": "web-svc", "namespace": "default"},
            "spec": {"ports": [{"port": 80}]}
        }]
        issues = m.check_backend_services(ingress, services)
        self.assertTrue(any("port" in i.lower() for i in issues))


class TestTLSCheck(unittest.TestCase):
    """Test TLS configuration."""

    def test_tls_valid(self):
        """Valid TLS config passes."""
        ingress = {
            "metadata": {"namespace": "default"},
            "spec": {
                "tls": [{
                    "hosts": ["example.com"],
                    "secretName": "tls-secret"
                }],
                "rules": [{"host": "example.com"}]
            }
        }
        secrets = [{
            "metadata": {"name": "tls-secret", "namespace": "default"},
            "type": "kubernetes.io/tls"
        }]
        issues = m.check_tls_config(ingress, secrets)
        self.assertEqual(len(issues), 0)

    def test_tls_secret_missing(self):
        """Missing TLS secret is flagged."""
        ingress = {
            "metadata": {"namespace": "default"},
            "spec": {
                "tls": [{
                    "hosts": ["example.com"],
                    "secretName": "tls-secret"
                }]
            }
        }
        secrets = []
        issues = m.check_tls_config(ingress, secrets)
        self.assertTrue(any("secret" in i.lower() for i in issues))

    def test_tls_host_mismatch(self):
        """TLS host not in rules is flagged."""
        ingress = {
            "metadata": {"namespace": "default"},
            "spec": {
                "tls": [{
                    "hosts": ["secure.example.com"],
                    "secretName": "tls-secret"
                }],
                "rules": [{"host": "example.com"}]
            }
        }
        secrets = [{
            "metadata": {"name": "tls-secret", "namespace": "default"},
            "type": "kubernetes.io/tls"
        }]
        issues = m.check_tls_config(ingress, secrets)
        self.assertTrue(any("host" in i.lower() for i in issues))


class TestIngressClassCheck(unittest.TestCase):
    """Test IngressClass validation."""

    def test_class_specified(self):
        """IngressClass specified."""
        ingress = {
            "metadata": {"name": "web"},
            "spec": {"ingressClassName": "nginx"}
        }
        classes = [{"metadata": {"name": "nginx"}}]
        issues = m.check_ingress_class(ingress, classes)
        self.assertEqual(len(issues), 0)

    def test_class_missing(self):
        """Missing IngressClass is flagged."""
        ingress = {
            "metadata": {"name": "web"},
            "spec": {"ingressClassName": "nginx"}
        }
        classes = []
        issues = m.check_ingress_class(ingress, classes)
        self.assertTrue(any("class" in i.lower() for i in issues))


class TestDiagnosis(unittest.TestCase):
    """Test full diagnosis."""

    def test_diagnose_404(self):
        """Diagnose 404 error."""
        result = m.diagnose_error_code(404)
        self.assertIn("path", result.lower())

    def test_diagnose_503(self):
        """Diagnose 503 error."""
        result = m.diagnose_error_code(503)
        self.assertIn("backend", result.lower())

    def test_diagnose_502(self):
        """Diagnose 502 error."""
        result = m.diagnose_error_code(502)
        self.assertIn("pod", result.lower())


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_missing_service_rec(self):
        """Recommendations for missing service."""
        issues = ["Service web-svc not found"]
        recs = m.get_recommendations(issues)
        self.assertTrue(any("service" in r.lower() for r in recs))

    def test_tls_rec(self):
        """Recommendations for TLS issues."""
        issues = ["TLS secret not found"]
        recs = m.get_recommendations(issues)
        self.assertTrue(any("secret" in r.lower() or "tls" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
