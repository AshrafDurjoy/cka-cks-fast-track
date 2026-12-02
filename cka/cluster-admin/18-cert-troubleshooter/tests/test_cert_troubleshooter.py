#!/usr/bin/env python3
"""Unit tests for Certificate/TLS troubleshooter."""

import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import cert_troubleshooter as m


class TestCertExpiry(unittest.TestCase):
    """Test certificate expiry detection."""

    def test_expired_cert(self):
        """Detect expired certificate."""
        expired = datetime.now() - timedelta(days=1)
        result = m.check_cert_status(expired)
        self.assertEqual(result["status"], "expired")

    def test_critical_cert(self):
        """Cert expiring in <7 days is critical."""
        expires_soon = datetime.now() + timedelta(days=5)
        result = m.check_cert_status(expires_soon)
        self.assertEqual(result["status"], "critical")

    def test_warning_cert(self):
        """Cert expiring in <30 days is warning."""
        expires = datetime.now() + timedelta(days=20)
        result = m.check_cert_status(expires)
        self.assertEqual(result["status"], "warning")

    def test_valid_cert(self):
        """Cert expiring in >30 days is valid."""
        expires = datetime.now() + timedelta(days=100)
        result = m.check_cert_status(expires)
        self.assertEqual(result["status"], "valid")


class TestKubeadmCerts(unittest.TestCase):
    """Test kubeadm certificate parsing."""

    def test_parse_check_expiration_output(self):
        """Parse kubeadm certs check-expiration output."""
        output = """
CERTIFICATE                EXPIRES                  RESIDUAL TIME
admin.conf                 Nov 30, 2027 12:00 UTC   364d
apiserver                  Nov 30, 2027 12:00 UTC   364d
apiserver-kubelet-client   Nov 30, 2027 12:00 UTC   364d
"""
        certs = m.parse_kubeadm_certs_output(output)
        self.assertEqual(len(certs), 3)
        self.assertEqual(certs[0]["name"], "admin.conf")
        self.assertEqual(certs[0]["residual"], "364d")


class TestCertComponents(unittest.TestCase):
    """Test Kubernetes component certificate mapping."""

    def test_apiserver_certs(self):
        """API server uses multiple certs."""
        certs = m.get_component_certs("kube-apiserver")
        self.assertIn("apiserver.crt", certs)

    def test_etcd_certs(self):
        """etcd has its own CA."""
        certs = m.get_component_certs("etcd")
        self.assertIn("server.crt", certs)


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_x509_error(self):
        """Diagnose x509 expired error."""
        error = "x509: certificate has expired or is not yet valid"
        diag = m.diagnose_cert_error(error)
        self.assertEqual(diag["issue"], "expired")

    def test_diagnose_unable_to_connect(self):
        """Diagnose unable to connect to server."""
        error = "Unable to connect to the server: x509: certificate signed by unknown authority"
        diag = m.diagnose_cert_error(error)
        self.assertEqual(diag["issue"], "unknown_ca")

    def test_diagnose_tls_handshake(self):
        """Diagnose TLS handshake failure."""
        error = "net/http: TLS handshake timeout"
        diag = m.diagnose_cert_error(error)
        self.assertEqual(diag["issue"], "tls_handshake")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_expired_recommendations(self):
        """Recommendations for expired cert."""
        diag = {"issue": "expired"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("renew" in r.lower() for r in recs))

    def test_unknown_ca_recommendations(self):
        """Recommendations for unknown CA."""
        diag = {"issue": "unknown_ca"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("kubeconfig" in r.lower() or "ca" in r.lower() for r in recs))


class TestCertPaths(unittest.TestCase):
    """Test certificate path resolution."""

    def test_pki_path(self):
        """Default PKI path."""
        path = m.get_cert_path("apiserver.crt")
        self.assertIn("/etc/kubernetes/pki", path)

    def test_etcd_pki_path(self):
        """etcd PKI path."""
        path = m.get_cert_path("etcd/server.crt")
        self.assertIn("etcd", path)


if __name__ == "__main__":
    unittest.main()
