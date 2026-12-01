"""Tests for ingress_audit.py: audit Ingress objects for a move off the retired ingress-nginx controller. Written before the code.
Status: run on the work Mac with fixture objects; never run on a cluster.

Sources, all search snippets with pages not opened: the community ingress-nginx controller was announced as retired on 11 Nov
2025, final releases came on 19 Mar 2026 and the repository was archived on 24 Mar 2026 (one snippet says end of life on 26
Mar); ingress2gateway 1.0 is the official migration tool; some annotations, mainly the snippet ones, have no Gateway API
equivalent; a three-category approach to annotations is a common way to plan the move.

Not checked: which annotation lands in which category below. The three lists are the course's judgement from memory, not a copy
of ingress2gateway's lists, and the tool's own counts (34 translated, 7 refused, from one snippet) are not reproduced.

Run: python3 cka/networking/12-ingress-to-gateway/tests/test_ingress_audit.py   (needs PyYAML)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import ingress_audit as ia  # noqa: E402

P = "nginx.ingress.kubernetes.io/"


def ing(name, annotations=None, cls="nginx", ns="shop", rules=None, tls=None, legacy_class=False):
    md = {"name": name, "namespace": ns}
    ann = dict(annotations or {})
    if legacy_class:
        ann["kubernetes.io/ingress.class"] = cls
    if ann:
        md["annotations"] = ann
    spec = {"rules": rules if rules is not None else [{"host": "shop.example.com", "http": {"paths": [
        {"path": "/", "pathType": "Prefix", "backend": {"service": {"name": "web", "port": {"number": 80}}}}]}}]}
    if not legacy_class and cls:
        spec["ingressClassName"] = cls
    if tls:
        spec["tls"] = tls
    return {"apiVersion": "networking.k8s.io/v1", "kind": "Ingress", "metadata": md, "spec": spec}


def lst(*items):
    return {"kind": "List", "items": list(items)}


class TestClassify(unittest.TestCase):
    def test_routing_annotations_translate(self):
        for a in ("ssl-redirect", "force-ssl-redirect", "rewrite-target", "canary", "canary-weight", "canary-by-header"):
            self.assertEqual(ia.classify(P + a), "translatable", a)

    def test_tuning_annotations_need_a_policy(self):
        for a in ("proxy-body-size", "proxy-read-timeout", "whitelist-source-range", "limit-rps", "enable-cors", "auth-url"):
            self.assertEqual(ia.classify(P + a), "policy", a)

    def test_snippets_have_no_equivalent(self):
        for a in ("configuration-snippet", "server-snippet", "auth-snippet", "stream-snippet", "modsecurity-snippet"):
            self.assertEqual(ia.classify(P + a), "none", a)

    def test_unknown_nginx_annotation_is_unknown_not_guessed(self):
        self.assertEqual(ia.classify(P + "something-new"), "unknown")

    def test_other_annotations_are_ignored(self):
        self.assertIsNone(ia.classify("cert-manager.io/cluster-issuer"))
        self.assertIsNone(ia.classify("kubernetes.io/ingress.class"))


class TestUsesNginx(unittest.TestCase):
    def test_class_name_nginx(self):
        self.assertTrue(ia.uses_ingress_nginx(ing("a")))

    def test_legacy_class_annotation(self):
        self.assertTrue(ia.uses_ingress_nginx(ing("a", legacy_class=True)))

    def test_other_controller_is_left_out(self):
        self.assertFalse(ia.uses_ingress_nginx(ing("a", cls="traefik")))

    def test_no_class_is_reported_as_unknown_class(self):
        self.assertIsNone(ia.uses_ingress_nginx(ing("a", cls=None)))

    def test_nginx_annotations_without_class_still_count(self):
        i = ing("a", {P + "rewrite-target": "/"}, cls=None)
        self.assertTrue(ia.uses_ingress_nginx(i))


class TestAudit(unittest.TestCase):
    def test_plain_ingress_has_nothing_to_flag(self):
        a = ia.audit(lst(ing("web")))
        self.assertEqual(a["ingresses"][0]["blockers"], [])
        self.assertEqual(a["exit_code"], 0)

    def test_snippet_is_a_blocker_and_a_security_note(self):
        a = ia.audit(lst(ing("web", {P + "configuration-snippet": "more_set_headers 'X: y';"})))
        i = a["ingresses"][0]
        self.assertEqual([b["annotation"] for b in i["blockers"]], [P + "configuration-snippet"])
        self.assertIn("security", i["blockers"][0]["note"].lower())
        self.assertEqual(a["exit_code"], 1)

    def test_policy_annotations_are_listed_but_do_not_block(self):
        a = ia.audit(lst(ing("web", {P + "proxy-body-size": "50m", P + "rewrite-target": "/"})))
        i = a["ingresses"][0]
        self.assertEqual([x["annotation"] for x in i["needs_policy"]], [P + "proxy-body-size"])
        self.assertEqual([x["annotation"] for x in i["translatable"]], [P + "rewrite-target"])
        self.assertEqual(a["exit_code"], 0)

    def test_annotation_values_are_never_echoed(self):
        a = ia.audit(lst(ing("web", {P + "auth-url": "https://user:hunter2@auth.example.com", P + "configuration-snippet": "secret-token-abc"})))
        text = ia.format_report(a)
        self.assertNotIn("hunter2", text)
        self.assertNotIn("secret-token-abc", text)

    def test_counts(self):
        a = ia.audit(lst(ing("a"), ing("b", {P + "server-snippet": "x"}), ing("c", cls="traefik"), ing("d", {P + "proxy-body-size": "1m"})))
        self.assertEqual(a["summary"], {"total": 4, "nginx": 3, "other": 1, "unknown_class": 0, "blocked": 1, "needs_policy": 1})

    def test_items_other_than_ingress_are_skipped(self):
        a = ia.audit(lst({"kind": "Service", "metadata": {"name": "x"}}, ing("a")))
        self.assertEqual(a["summary"]["total"], 1)

    def test_bad_input(self):
        for bad in ([], "x", {"kind": "List"}):
            with self.assertRaises(ValueError):
                ia.audit(bad)

    def test_single_ingress_object_is_accepted(self):
        self.assertEqual(ia.audit(ing("solo"))["summary"]["total"], 1)


class TestReport(unittest.TestCase):
    def test_report_names_the_retirement_and_next_steps(self):
        text = ia.format_report(ia.audit(lst(ing("web", {P + "server-snippet": "x"}))))
        self.assertIn("retired", text)
        self.assertIn("shop/web", text)
        self.assertIn("server-snippet", text)
        self.assertNotIn("\u2014", text)

    def test_clean_report(self):
        text = ia.format_report(ia.audit(lst(ing("web"))))
        self.assertIn("No blockers", text)


class TestPerf(unittest.TestCase):
    def test_5000_ingresses_under_a_second(self):
        items = [ing(f"i{i}", {P + "proxy-body-size": "1m", P + "rewrite-target": "/", "cert-manager.io/cluster-issuer": "x"}, ns=f"n{i % 50}") for i in range(5000)]
        t = time.time()
        ia.audit(lst(*items))
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
