#!/usr/bin/env python3
"""Unit tests for DNS troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import dns_analyzer as m


class TestResolvConfParsing(unittest.TestCase):
    """Test resolv.conf parsing."""

    def test_parse_resolv_conf(self):
        """Parse standard resolv.conf."""
        content = """nameserver 10.96.0.10
search default.svc.cluster.local svc.cluster.local cluster.local
options ndots:5"""
        result = m.parse_resolv_conf(content)
        self.assertEqual(result["nameservers"], ["10.96.0.10"])
        self.assertEqual(result["ndots"], 5)
        self.assertIn("default.svc.cluster.local", result["search"])

    def test_parse_multiple_nameservers(self):
        """Parse multiple nameservers."""
        content = """nameserver 10.96.0.10
nameserver 8.8.8.8"""
        result = m.parse_resolv_conf(content)
        self.assertEqual(len(result["nameservers"]), 2)


class TestCoreDNSConfigCheck(unittest.TestCase):
    """Test CoreDNS configuration analysis."""

    def test_valid_corefile(self):
        """Valid Corefile passes."""
        corefile = """.:53 {
    errors
    health
    kubernetes cluster.local in-addr.arpa ip6.arpa {
        pods insecure
        fallthrough in-addr.arpa ip6.arpa
    }
    forward . /etc/resolv.conf
    cache 30
    loop
    reload
    loadbalance
}"""
        issues = m.check_corefile(corefile)
        self.assertEqual(len(issues), 0)

    def test_missing_kubernetes_plugin(self):
        """Flag missing kubernetes plugin."""
        corefile = """.:53 {
    forward . 8.8.8.8
    cache 30
}"""
        issues = m.check_corefile(corefile)
        self.assertTrue(any("kubernetes" in i.lower() for i in issues))

    def test_missing_forward(self):
        """Flag missing forward plugin."""
        corefile = """.:53 {
    kubernetes cluster.local
    cache 30
}"""
        issues = m.check_corefile(corefile)
        self.assertTrue(any("forward" in i.lower() for i in issues))


class TestServiceResolution(unittest.TestCase):
    """Test service resolution checking."""

    def test_service_fqdn_format(self):
        """Generate correct service FQDN."""
        fqdn = m.get_service_fqdn("web", "default", "cluster.local")
        self.assertEqual(fqdn, "web.default.svc.cluster.local")

    def test_headless_service_fqdn(self):
        """Generate headless service FQDN."""
        fqdn = m.get_pod_fqdn("web-0", "web", "default", "cluster.local")
        self.assertEqual(fqdn, "web-0.web.default.svc.cluster.local")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_no_nameserver(self):
        """Diagnose missing nameserver."""
        resolv_conf = {"nameservers": [], "search": [], "ndots": 5}
        diag = m.diagnose_dns_config(resolv_conf, None)
        self.assertEqual(diag["issue"], "no_nameserver")

    def test_diagnose_wrong_nameserver(self):
        """Diagnose wrong nameserver (not CoreDNS)."""
        resolv_conf = {"nameservers": ["8.8.8.8"], "search": [], "ndots": 5}
        diag = m.diagnose_dns_config(resolv_conf, None)
        self.assertEqual(diag["issue"], "wrong_nameserver")

    def test_diagnose_low_ndots(self):
        """Diagnose low ndots value."""
        resolv_conf = {"nameservers": ["10.96.0.10"], "search": ["default.svc.cluster.local"], "ndots": 1}
        diag = m.diagnose_dns_config(resolv_conf, None)
        self.assertEqual(diag["issue"], "low_ndots")

    def test_diagnose_healthy(self):
        """Healthy DNS config."""
        resolv_conf = {
            "nameservers": ["10.96.0.10"],
            "search": ["default.svc.cluster.local"],
            "ndots": 5
        }
        corefile = """.:53 {
    kubernetes cluster.local
    forward . /etc/resolv.conf
    loop
}"""
        diag = m.diagnose_dns_config(resolv_conf, corefile)
        self.assertEqual(diag["issue"], "none")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_no_nameserver_rec(self):
        """Recommendations for no nameserver."""
        diag = {"issue": "no_nameserver"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("nameserver" in r.lower() or "resolv" in r.lower() for r in recs))

    def test_coredns_down_rec(self):
        """Recommendations for CoreDNS down."""
        diag = {"issue": "coredns_not_running"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("coredns" in r.lower() or "pod" in r.lower() for r in recs))


class TestDebugCommands(unittest.TestCase):
    """Test debug command generation."""

    def test_nslookup_command(self):
        """Generate nslookup command."""
        cmd = m.get_debug_command("nslookup", "kubernetes.default")
        self.assertIn("nslookup", cmd)
        self.assertIn("kubernetes.default", cmd)

    def test_dig_command(self):
        """Generate dig command."""
        cmd = m.get_debug_command("dig", "web.default.svc.cluster.local")
        self.assertIn("dig", cmd)
        self.assertIn("web.default", cmd)


if __name__ == "__main__":
    unittest.main()
