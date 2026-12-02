"""Tests for dns_fanout.py: count the DNS queries a lookup costs under ndots and search domains. Written before the code.
Status: run on the work Mac with made-up resolver settings; never compared with a real resolver or packet capture.

Model (glibc style, from search snippets and the usual description, not checked against resolver docs): a name that ends in a dot is
tried as is. A name with at least ndots dots is tried as an absolute name first, then with each search domain. A name with fewer
dots is tried with each search domain first, then as an absolute name. Each try sends an A and an AAAA query (2 families), and the
first try that returns an address ends the lookup. Not modelled: musl (Alpine) sending queries in parallel, retries and timeouts, TCP
fallback, the cache in CoreDNS or NodeLocal DNSCache.

Run: python3 cka/networking/13-dns-fanout/tests/test_dns_fanout.py   (stdlib only)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import dns_fanout as df  # noqa: E402

CLUSTER = """search shop.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.96.0.10
options ndots:5
"""
EXISTS = {"payments.shop.svc.cluster.local.", "api.stripe.com.", "db.shop.svc.cluster.local.", "example.org."}


def resolv(text=CLUSTER):
    return df.parse_resolv(text)


class TestParse(unittest.TestCase):
    def test_cluster_default(self):
        r = resolv()
        self.assertEqual(r["search"], ["shop.svc.cluster.local", "svc.cluster.local", "cluster.local"])
        self.assertEqual(r["ndots"], 5)
        self.assertEqual(r["nameservers"], ["10.96.0.10"])

    def test_defaults_when_missing(self):
        r = df.parse_resolv("nameserver 1.1.1.1\n")
        self.assertEqual((r["search"], r["ndots"]), ([], 1))

    def test_comments_and_blank_lines_and_extra_options(self):
        r = df.parse_resolv("# x\n\nsearch a.b c.d\noptions timeout:2 ndots:3 attempts:5\n")
        self.assertEqual((r["search"], r["ndots"]), (["a.b", "c.d"], 3))

    def test_bad_ndots_is_rejected(self):
        with self.assertRaises(ValueError):
            df.parse_resolv("options ndots:lots\n")


class TestExpand(unittest.TestCase):
    def test_short_name_tries_search_domains_first(self):
        self.assertEqual(df.expand("payments", resolv())[0], "payments.shop.svc.cluster.local.")
        self.assertEqual(df.expand("payments", resolv())[-1], "payments.")

    def test_external_name_with_few_dots_tries_search_domains_before_itself(self):
        c = df.expand("api.stripe.com", resolv())
        self.assertEqual(c[-1], "api.stripe.com.")
        self.assertEqual(len(c), 4)

    def test_name_with_enough_dots_goes_absolute_first(self):
        c = df.expand("a.b.c.d.example.org", resolv())
        self.assertEqual(c[0], "a.b.c.d.example.org.")

    def test_trailing_dot_is_tried_alone(self):
        self.assertEqual(df.expand("api.stripe.com.", resolv()), ["api.stripe.com."])

    def test_ndots_two_makes_three_dot_names_absolute_first(self):
        c = df.expand("api.stripe.com", resolv(), ndots=2)
        self.assertEqual(c[0], "api.stripe.com.")


class TestCost(unittest.TestCase):
    def test_in_cluster_short_name_costs_one_try(self):
        c = df.cost("payments", resolv(), EXISTS)
        self.assertEqual((c["tries"], c["queries"], c["wasted_queries"]), (1, 2, 0))

    def test_external_name_wastes_a_try_per_search_domain(self):
        c = df.cost("api.stripe.com", resolv(), EXISTS)
        self.assertEqual((c["tries"], c["queries"], c["wasted_queries"]), (4, 8, 6))
        self.assertEqual(c["answered_by"], "api.stripe.com.")

    def test_trailing_dot_removes_the_waste(self):
        c = df.cost("api.stripe.com.", resolv(), EXISTS)
        self.assertEqual((c["queries"], c["wasted_queries"]), (2, 0))

    def test_ndots_two_cuts_the_waste_for_external_names(self):
        c = df.cost("api.stripe.com", resolv(), EXISTS, ndots=2)
        self.assertEqual((c["queries"], c["wasted_queries"]), (2, 0))

    def test_ndots_two_costs_a_try_for_service_dot_namespace_dot_svc_names(self):
        # db.shop.svc has 2 dots. With ndots 5 it tries shop.svc.cluster.local and svc.cluster.local first (2 wasted tries, 4 queries) and
        # resolves on cluster.local. With ndots 2 it is tried as an absolute name first: 1 more wasted try, 6 wasted queries in all.
        # (The first draft of this test said 0 wasted for ndots 5: wrong, the expansion order does not hit on the first try.)
        c5 = df.cost("db.shop.svc", resolv(), EXISTS)
        c2 = df.cost("db.shop.svc", resolv(), EXISTS, ndots=2)
        self.assertEqual(c5["wasted_queries"], 4)
        self.assertEqual(c2["wasted_queries"], 6)

    def test_name_that_never_resolves_costs_every_try(self):
        c = df.cost("nope.example.net", resolv(), EXISTS)
        self.assertIsNone(c["answered_by"])
        self.assertEqual((c["tries"], c["queries"], c["wasted_queries"]), (4, 8, 8))

    def test_one_family_halves_the_queries(self):
        c = df.cost("api.stripe.com", resolv(), EXISTS, families=1)
        self.assertEqual(c["queries"], 4)


class TestFleet(unittest.TestCase):
    def test_fleet_totals_and_saving(self):
        names = {"api.stripe.com": 100, "payments": 400, "example.org": 50}   # lookups per second
        f = df.fleet(names, resolv(), EXISTS)
        self.assertEqual(f["queries_per_second"], 100 * 8 + 400 * 2 + 50 * 8)
        self.assertEqual(f["wasted_per_second"], 100 * 6 + 0 + 50 * 6)
        # ndots 2 only helps names with 2 or more dots: api.stripe.com yes, one-dot example.org no (first draft counted both: wrong)
        self.assertEqual(f["saved_by_ndots2"], 100 * 6)
        self.assertEqual(f["worst"][0][0], "api.stripe.com")

    def test_empty_fleet(self):
        self.assertEqual(df.fleet({}, resolv(), EXISTS)["queries_per_second"], 0)

    def test_negative_rate_rejected(self):
        with self.assertRaises(ValueError):
            df.fleet({"a.b": -1}, resolv(), EXISTS)


class TestReport(unittest.TestCase):
    def test_trailing_dot_on_a_short_cluster_name_is_shown_as_no_answer(self):
        t = df.report(["db.shop.svc"], resolv(), EXISTS)
        self.assertIn("no answer", t)

    def test_report_gives_the_three_fixes_and_the_tradeoff(self):
        t = df.report(["api.stripe.com", "payments", "db.shop.svc"], resolv(), EXISTS)
        self.assertIn("trailing dot", t)
        self.assertIn("ndots", t)
        self.assertIn("NodeLocal", t)
        self.assertIn("db.shop.svc", t)
        self.assertNotIn("\u2014", t)


class TestPerf(unittest.TestCase):
    def test_50000_lookups_under_a_second(self):
        r = resolv()
        t = time.time()
        for i in range(50000):
            df.cost(f"host{i % 100}.example.org", r, EXISTS)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
