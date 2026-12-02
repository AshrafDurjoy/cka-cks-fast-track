"""Tests for converter.py: turn plain Ingress objects into a Gateway and HTTPRoutes. Written before the code.
Status: run on the work Mac with fixture objects; the output was never applied to a cluster.

Checked against the Gateway API docs pages opened this cycle (gateway-api.sigs.k8s.io, redirect and rewrite guide): HTTPRoute
fields parentRefs (name, sectionName), hostnames, rules[].matches[].path (type PathPrefix, value), rules[].filters[] with type
RequestRedirect (requestRedirect.scheme, statusCode, path) and type URLRewrite (urlRewrite.hostname, path.type
ReplacePrefixMatch with replacePrefixMatch), rules[].backendRefs (name, port, weight). The existing lab 09 uses a Gateway with
gatewayClassName and listeners (name, protocol, port, hostname, allowedRoutes.namespaces.from).

Not checked: Gateway listener tls.mode and certificateRefs, the choice of status code 301 for ssl-redirect (ingress-nginx used 308,
from memory), and what ingress-nginx does by default with TLS.

Run: python3 cka/networking/12-ingress-to-gateway/tests/test_converter.py   (needs PyYAML)
"""

import os
import sys
import time
import unittest

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import converter as cv  # noqa: E402

P = "nginx.ingress.kubernetes.io/"


def ing(name="web", host="shop.example.com", paths=None, ann=None, tls=None, ns="shop", cls="nginx"):
    paths = paths or [("/", "Prefix", "web", 80)]
    spec = {"ingressClassName": cls, "rules": [{"host": host, "http": {"paths": [
        {"path": p, "pathType": t, "backend": {"service": {"name": s, "port": ({"number": n} if isinstance(n, int) else {"name": n})}}}
        for p, t, s, n in paths]}}]}
    if tls:
        spec["tls"] = tls
    md = {"name": name, "namespace": ns}
    if ann:
        md["annotations"] = ann
    return {"apiVersion": "networking.k8s.io/v1", "kind": "Ingress", "metadata": md, "spec": spec}


def lst(*items):
    return {"kind": "List", "items": list(items)}


def route(res, name=None):
    rs = [r for r in res["routes"] if name is None or r["metadata"]["name"] == name]
    return rs[0]


class TestBasics(unittest.TestCase):
    def test_host_path_backend(self):
        res = cv.convert(lst(ing(paths=[("/api", "Prefix", "api", 8080), ("/health", "Exact", "web", 80)])), gateway_class="envoy")
        r = route(res)
        self.assertEqual(r["apiVersion"], "gateway.networking.k8s.io/v1")
        self.assertEqual(r["kind"], "HTTPRoute")
        self.assertEqual(r["spec"]["hostnames"], ["shop.example.com"])
        rules = r["spec"]["rules"]
        self.assertEqual(rules[0]["matches"], [{"path": {"type": "PathPrefix", "value": "/api"}}])
        self.assertEqual(rules[0]["backendRefs"], [{"name": "api", "port": 8080}])
        self.assertEqual(rules[1]["matches"][0]["path"]["type"], "Exact")

    def test_gateway_has_http_listener_and_the_class(self):
        res = cv.convert(lst(ing()), gateway_class="envoy", gateway_name="edge")
        g = res["gateway"]
        self.assertEqual((g["kind"], g["metadata"]["name"], g["spec"]["gatewayClassName"]), ("Gateway", "edge", "envoy"))
        http = [l for l in g["spec"]["listeners"] if l["name"] == "http"][0]
        self.assertEqual((http["protocol"], http["port"]), ("HTTP", 80))
        self.assertEqual(route(res)["spec"]["parentRefs"][0], {"name": "edge", "sectionName": "http"})

    def test_ingress_without_host_has_no_hostnames(self):
        r = route(cv.convert(lst(ing(host=None)), gateway_class="x"))
        self.assertNotIn("hostnames", r["spec"])

    def test_implementation_specific_path_type_is_skipped_with_a_reason(self):
        res = cv.convert(lst(ing(paths=[("/x.*", "ImplementationSpecific", "web", 80)])), gateway_class="x")
        self.assertEqual(res["routes"], [])
        self.assertIn("ImplementationSpecific", res["skipped"][0]["reason"])

    def test_named_backend_port_is_skipped_with_a_reason(self):
        res = cv.convert(lst(ing(paths=[("/", "Prefix", "web", "http")])), gateway_class="x")
        self.assertEqual(res["routes"], [])
        self.assertIn("port name", res["skipped"][0]["reason"])

    def test_other_controllers_are_left_alone(self):
        res = cv.convert(lst(ing(cls="traefik")), gateway_class="x")
        self.assertEqual(res["routes"], [])
        self.assertEqual(res["skipped"][0]["reason"], "not an ingress-nginx Ingress")

    def test_ingress_in_another_namespace_is_skipped(self):
        res = cv.convert(lst(ing(name="a", ns="shop"), ing(name="b", ns="other")), gateway_class="x", namespace="shop")
        self.assertEqual([r["metadata"]["name"] for r in res["routes"]], ["a"])
        self.assertIn("ReferenceGrant", res["skipped"][0]["reason"])


class TestAnnotations(unittest.TestCase):
    def test_snippet_blocks_the_whole_ingress(self):
        res = cv.convert(lst(ing(ann={P + "configuration-snippet": "x"})), gateway_class="x")
        self.assertEqual(res["routes"], [])
        self.assertIn("no Gateway API equivalent", res["skipped"][0]["reason"])

    def test_policy_annotation_converts_but_is_listed_as_unconverted(self):
        res = cv.convert(lst(ing(ann={P + "proxy-body-size": "50m"})), gateway_class="x")
        r = route(res)
        self.assertEqual(r["metadata"]["annotations"]["ingress-migration/unconverted"], P + "proxy-body-size")
        self.assertEqual(res["warnings"][0]["annotation"], P + "proxy-body-size")

    def test_values_are_never_copied_into_the_output(self):
        res = cv.convert(lst(ing(ann={P + "auth-url": "https://user:hunter2@auth.example.com"})), gateway_class="x")
        self.assertNotIn("hunter2", yaml.safe_dump(res["routes"]) + yaml.safe_dump(res["warnings"]))

    def test_rewrite_target_with_a_plain_path(self):
        r = route(cv.convert(lst(ing(paths=[("/api", "Prefix", "api", 80)], ann={P + "rewrite-target": "/"})), gateway_class="x"))
        f = r["spec"]["rules"][0]["filters"][0]
        self.assertEqual(f["type"], "URLRewrite")
        self.assertEqual(f["urlRewrite"]["path"], {"type": "ReplacePrefixMatch", "replacePrefixMatch": "/"})

    def test_rewrite_target_with_capture_groups_is_not_converted(self):
        res = cv.convert(lst(ing(ann={P + "rewrite-target": "/$2"})), gateway_class="x")
        self.assertNotIn("filters", route(res)["spec"]["rules"][0])
        self.assertEqual(res["warnings"][0]["annotation"], P + "rewrite-target")

    def test_ssl_redirect_makes_a_second_route_on_the_http_listener(self):
        res = cv.convert(lst(ing(ann={P + "ssl-redirect": "true"}, tls=[{"hosts": ["shop.example.com"], "secretName": "shop-tls"}])), gateway_class="x")
        names = sorted(r["metadata"]["name"] for r in res["routes"])
        self.assertEqual(names, ["web", "web-redirect"])
        red = route(res, "web-redirect")
        self.assertEqual(red["spec"]["parentRefs"][0]["sectionName"], "http")
        self.assertEqual(red["spec"]["rules"][0]["filters"][0], {"type": "RequestRedirect", "requestRedirect": {"scheme": "https", "statusCode": 301}})
        main = route(res, "web")
        self.assertNotIn("http", [p["sectionName"] for p in main["spec"]["parentRefs"]])

    def test_ssl_redirect_false_is_ignored(self):
        res = cv.convert(lst(ing(ann={P + "ssl-redirect": "false"})), gateway_class="x")
        self.assertEqual([r["metadata"]["name"] for r in res["routes"]], ["web"])

    def test_canary_ingress_is_skipped_with_a_pointer(self):
        res = cv.convert(lst(ing(name="web-canary", ann={P + "canary": "true", P + "canary-weight": "20"})), gateway_class="x")
        self.assertEqual(res["routes"], [])
        self.assertIn("backendRefs weights", res["skipped"][0]["reason"])


class TestTls(unittest.TestCase):
    def test_tls_host_gets_an_https_listener_and_the_route_attaches_to_it(self):
        res = cv.convert(lst(ing(tls=[{"hosts": ["shop.example.com"], "secretName": "shop-tls"}])), gateway_class="x")
        ls = {l["name"]: l for l in res["gateway"]["spec"]["listeners"]}
        https = [l for n, l in ls.items() if n.startswith("https")][0]
        self.assertEqual((https["protocol"], https["port"], https["hostname"]), ("HTTPS", 443, "shop.example.com"))
        self.assertEqual(https["tls"]["certificateRefs"], [{"name": "shop-tls"}])
        sections = [p["sectionName"] for p in route(res)["spec"]["parentRefs"]]
        self.assertIn("http", sections)
        self.assertIn(https["name"], sections)

    def test_same_host_in_two_ingresses_shares_one_listener(self):
        tls = [{"hosts": ["shop.example.com"], "secretName": "shop-tls"}]
        res = cv.convert(lst(ing(name="a", tls=tls), ing(name="b", tls=tls)), gateway_class="x")
        self.assertEqual(len([l for l in res["gateway"]["spec"]["listeners"] if l["protocol"] == "HTTPS"]), 1)

    def test_two_secrets_for_one_host_is_reported(self):
        res = cv.convert(lst(ing(name="a", tls=[{"hosts": ["shop.example.com"], "secretName": "one"}]),
                             ing(name="b", tls=[{"hosts": ["shop.example.com"], "secretName": "two"}])), gateway_class="x")
        self.assertTrue(any("two different secrets" in s["reason"] for s in res["skipped"]))


class TestOutput(unittest.TestCase):
    def test_yaml_is_valid_and_has_no_em_dash(self):
        text = cv.to_yaml(cv.convert(lst(ing(tls=[{"hosts": ["shop.example.com"], "secretName": "s"}], ann={P + "ssl-redirect": "true"})), gateway_class="x"))
        docs = list(yaml.safe_load_all(text))
        self.assertEqual(sorted(d["kind"] for d in docs), ["Gateway", "HTTPRoute", "HTTPRoute"])
        self.assertNotIn("\u2014", text)

    def test_bad_input(self):
        for bad in ([], "x", {"kind": "List"}):
            with self.assertRaises(ValueError):
                cv.convert(bad, gateway_class="x")

    def test_gateway_class_is_required(self):
        with self.assertRaises(ValueError):
            cv.convert(lst(ing()), gateway_class="")


class TestPerf(unittest.TestCase):
    def test_2000_ingresses_under_a_second(self):
        items = [ing(name=f"i{i}", host=f"h{i}.example.com", paths=[("/a", "Prefix", "a", 80), ("/b", "Exact", "b", 80)]) for i in range(2000)]
        t = time.time()
        cv.convert(lst(*items), gateway_class="x")
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
