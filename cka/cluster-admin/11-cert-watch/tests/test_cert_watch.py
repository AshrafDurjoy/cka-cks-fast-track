"""Tests for cert_watch.py: rank certificate expiry from `kubeadm certs check-expiration` text and cert-manager Certificate objects.
Written before the code. Status: run on the work Mac with fixture text; never run against a real cluster.

Not checked (the kubeadm certificate page was not opened; search snippets say kubeadm client certificates expire after 1 year and that an
expired certificate gives kubectl "x509: certificate has expired or is not yet valid", a controller-manager that loses its lease and
NotReady workers): the exact column layout of `kubeadm certs check-expiration` (from memory) and the cert-manager status field names
notAfter, renewalTime and the Ready condition (from memory).

Run: python3 cka/cluster-admin/11-cert-watch/tests/test_cert_watch.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import cert_watch as cw  # noqa: E402

NOW = datetime(2026, 12, 1, 21, 30, tzinfo=timezone.utc)

KUBEADM = """[check-expiration] Reading configuration from the cluster...
[check-expiration] FYI: You can look at this config file with 'kubectl -n kube-system get cm kubeadm-config -o yaml'

CERTIFICATE                EXPIRES                  RESIDUAL TIME   CERTIFICATE AUTHORITY   EXTERNALLY MANAGED
admin.conf                 Dec 08, 2026 21:30 UTC   7d              ca                      no
apiserver                  Dec 01, 2027 21:30 UTC   364d            ca                      no
apiserver-etcd-client      Dec 20, 2026 21:30 UTC   18d             etcd-ca                 no
controller-manager.conf    Nov 30, 2026 21:30 UTC   <invalid>       ca                      no
front-proxy-client         Dec 01, 2027 21:30 UTC   364d            front-proxy-ca          no

CERTIFICATE AUTHORITY   EXPIRES                  RESIDUAL TIME   EXTERNALLY MANAGED
ca                      Nov 29, 2036 21:30 UTC   9y              no
front-proxy-ca          Nov 29, 2036 21:30 UTC   9y              no
"""


def cm(name, not_after, renewal=None, ready=True, ns="shop"):
    st = {"notAfter": not_after, "conditions": [{"type": "Ready", "status": "True" if ready else "False"}]}
    if renewal:
        st["renewalTime"] = renewal
    return {"kind": "Certificate", "metadata": {"name": name, "namespace": ns}, "spec": {"secretName": name + "-tls"}, "status": st}


class TestKubeadm(unittest.TestCase):
    def test_parses_certificates_and_authorities(self):
        rows = cw.parse_kubeadm(KUBEADM)
        names = [r["name"] for r in rows]
        self.assertEqual(names, ["admin.conf", "apiserver", "apiserver-etcd-client", "controller-manager.conf", "front-proxy-client", "ca", "front-proxy-ca"])

    def test_expiry_is_read_as_a_utc_time(self):
        r = {x["name"]: x for x in cw.parse_kubeadm(KUBEADM)}
        self.assertEqual(r["admin.conf"]["expires"], datetime(2026, 12, 8, 21, 30, tzinfo=timezone.utc))

    def test_ca_rows_are_marked(self):
        r = {x["name"]: x for x in cw.parse_kubeadm(KUBEADM)}
        self.assertTrue(r["ca"]["is_ca"])
        self.assertFalse(r["apiserver"]["is_ca"])

    def test_externally_managed_is_kept(self):
        t = KUBEADM.replace("front-proxy-client         Dec 01, 2027 21:30 UTC   364d            front-proxy-ca          no",
                            "front-proxy-client         Dec 01, 2027 21:30 UTC   364d            front-proxy-ca          yes")
        r = {x["name"]: x for x in cw.parse_kubeadm(t)}
        self.assertTrue(r["front-proxy-client"]["external"])

    def test_text_without_a_table_is_rejected(self):
        with self.assertRaises(ValueError):
            cw.parse_kubeadm("error: could not read the config\n")


class TestCertManager(unittest.TestCase):
    def test_reads_expiry_renewal_and_ready(self):
        rows = cw.parse_certmanager({"kind": "List", "items": [cm("web", "2026-12-10T00:00:00Z", "2026-12-05T00:00:00Z")]})
        r = rows[0]
        self.assertEqual(r["name"], "shop/web")
        self.assertEqual(r["expires"], datetime(2026, 12, 10, tzinfo=timezone.utc))
        self.assertEqual(r["renewal"], datetime(2026, 12, 5, tzinfo=timezone.utc))
        self.assertTrue(r["ready"])

    def test_missing_status_is_unknown_not_fine(self):
        rows = cw.parse_certmanager({"kind": "List", "items": [{"kind": "Certificate", "metadata": {"name": "new", "namespace": "x"}, "status": {}}]})
        self.assertIsNone(rows[0]["expires"])

    def test_other_kinds_are_skipped(self):
        rows = cw.parse_certmanager({"kind": "List", "items": [{"kind": "Secret", "metadata": {"name": "s"}}]})
        self.assertEqual(rows, [])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            cw.parse_certmanager([])


class TestAssess(unittest.TestCase):
    def test_levels_from_days_left(self):
        rows = cw.parse_kubeadm(KUBEADM)
        a = {x["name"]: x for x in cw.assess(rows, NOW)}
        self.assertEqual(a["admin.conf"]["level"], "critical")      # 7 days
        self.assertEqual(a["apiserver-etcd-client"]["level"], "warning")  # 19 days (just under 30)
        self.assertEqual(a["apiserver"]["level"], "ok")
        self.assertEqual(a["controller-manager.conf"]["level"], "expired")
        self.assertEqual(a["ca"]["level"], "ok")

    def test_thresholds_can_be_changed(self):
        rows = cw.parse_kubeadm(KUBEADM)
        a = {x["name"]: x for x in cw.assess(rows, NOW, critical_days=30, warning_days=90)}
        self.assertEqual(a["apiserver-etcd-client"]["level"], "critical")

    def test_sorted_soonest_first(self):
        a = cw.assess(cw.parse_kubeadm(KUBEADM), NOW)
        self.assertEqual(a[0]["name"], "controller-manager.conf")
        self.assertEqual(a[1]["name"], "admin.conf")

    def test_certmanager_renewal_overdue_is_flagged(self):
        rows = cw.parse_certmanager({"kind": "List", "items": [cm("web", "2026-12-20T00:00:00Z", "2026-11-28T00:00:00Z")]})
        a = cw.assess(rows, NOW)[0]
        self.assertTrue(a["renewal_overdue"])
        self.assertEqual(a["level"], "warning")

    def test_certmanager_not_ready_is_flagged(self):
        rows = cw.parse_certmanager({"kind": "List", "items": [cm("web", "2027-06-01T00:00:00Z", ready=False)]})
        a = cw.assess(rows, NOW)[0]
        self.assertEqual(a["level"], "warning")
        self.assertIn("not Ready", a["notes"])

    def test_unknown_expiry_is_a_warning(self):
        rows = [{"name": "x/y", "expires": None, "source": "cert-manager"}]
        self.assertEqual(cw.assess(rows, NOW)[0]["level"], "warning")

    def test_externally_managed_is_noted(self):
        rows = cw.parse_kubeadm(KUBEADM.replace("admin.conf                 Dec 08, 2026 21:30 UTC   7d              ca                      no",
                                                "admin.conf                 Dec 08, 2026 21:30 UTC   7d              ca                      yes"))
        a = {x["name"]: x for x in cw.assess(rows, NOW)}
        self.assertIn("externally managed", a["admin.conf"]["notes"])


class TestReport(unittest.TestCase):
    def test_exit_codes(self):
        a = cw.assess(cw.parse_kubeadm(KUBEADM), NOW)
        self.assertEqual(cw.exit_code(a), 2)
        self.assertEqual(cw.exit_code([x for x in a if x["level"] in ("ok",)]), 0)
        self.assertEqual(cw.exit_code([x for x in a if x["level"] == "warning"]), 1)

    def test_report_lists_the_renew_command_for_kubeadm_rows(self):
        text = cw.report(cw.assess(cw.parse_kubeadm(KUBEADM), NOW), NOW)
        self.assertIn("EXPIRED", text)
        self.assertIn("kubeadm certs renew", text)
        self.assertIn("controller-manager.conf", text)
        self.assertNotIn("\u2014", text)

    def test_all_ok_report(self):
        rows = [r for r in cw.parse_kubeadm(KUBEADM) if r["name"] in ("apiserver", "ca")]
        self.assertIn("All certificates are more than", cw.report(cw.assess(rows, NOW), NOW))


class TestPerf(unittest.TestCase):
    def test_20000_certificates_under_a_second(self):
        items = [cm(f"c{i}", f"2027-0{1 + i % 9}-15T00:00:00Z", "2026-12-20T00:00:00Z", ns=f"n{i % 40}") for i in range(20000)]
        t = time.time()
        cw.assess(cw.parse_certmanager({"kind": "List", "items": items}), NOW)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
