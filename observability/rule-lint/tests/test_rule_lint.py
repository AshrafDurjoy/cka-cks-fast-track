"""Tests for rule_lint.py, written first. Run: python3 observability/rule-lint/tests/test_rule_lint.py
Status: run on the work Mac, offline. Fixtures are small rule files written by hand from the patterns in the kubernetes-mixin alerts
(snippet only, the source page was not opened) and from the pull request discussion about a restart-reason alert (snippet only).
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import rule_lint as rl  # noqa: E402


def rule(expr, alert="A", for_="10m", severity="warning", annotations=None):
    r = {"alert": alert, "expr": expr, "labels": {"severity": severity} if severity else {},
         "annotations": annotations if annotations is not None else {"summary": "s", "runbook": "r.md"}}
    if for_ is not None:
        r["for"] = for_
    return r


def codes(findings):
    return sorted(f.code for f in findings)


class RangeParse(unittest.TestCase):
    def test_seconds(self):
        self.assertEqual(rl.parse_duration("90s"), 90)

    def test_minutes_hours_days(self):
        self.assertEqual(rl.parse_duration("5m"), 300)
        self.assertEqual(rl.parse_duration("2h"), 7200)
        self.assertEqual(rl.parse_duration("1d"), 86400)

    def test_compound(self):
        self.assertEqual(rl.parse_duration("1h30m"), 5400)

    def test_bad_value_is_none(self):
        self.assertIsNone(rl.parse_duration("soon"))

    def test_ranges_in_expression(self):
        self.assertEqual(rl.ranges("rate(a[1m]) + rate(b[15m]) + c[5m:1m]"), [60, 900, 300])


class Checks(unittest.TestCase):
    def test_clean_rule_has_no_findings(self):
        self.assertEqual(rl.lint_rule(rule("rate(x_total[5m]) > 1")), [])

    def test_missing_for_is_warned(self):
        self.assertEqual(codes(rl.lint_rule(rule("x > 1", for_=None))), ["no-for"])

    def test_for_zero_is_warned_like_missing(self):
        self.assertEqual(codes(rl.lint_rule(rule("x > 1", for_="0s"))), ["no-for"])

    def test_missing_severity(self):
        self.assertEqual(codes(rl.lint_rule(rule("x > 1", severity=None))), ["no-severity"])

    def test_missing_summary(self):
        self.assertEqual(codes(rl.lint_rule(rule("x > 1", annotations={"runbook": "r.md"}))), ["no-summary"])

    def test_message_counts_as_summary(self):
        self.assertEqual(rl.lint_rule(rule("x > 1", annotations={"message": "m", "runbook_url": "u"})), [])

    def test_missing_runbook(self):
        self.assertEqual(codes(rl.lint_rule(rule("x > 1", annotations={"summary": "s"}))), ["no-runbook"])

    def test_short_range_is_warned(self):
        self.assertEqual(codes(rl.lint_rule(rule("rate(x_total[1m]) > 1"))), ["short-range"])

    def test_two_minute_range_is_fine(self):
        self.assertEqual(rl.lint_rule(rule("rate(x_total[2m]) > 1")), [])

    def test_stale_terminated_reason_is_an_error(self):
        f = rl.lint_rule(rule('kube_pod_container_status_last_terminated_reason{reason="OOMKilled"} == 1'))
        self.assertEqual(codes(f), ["stale-reason"])
        self.assertEqual(f[0].level, "error")

    def test_terminated_reason_joined_with_restart_increase_is_fine(self):
        e = ('kube_pod_container_status_last_terminated_reason{reason="OOMKilled"} == 1 '
             'and on (namespace, pod, container) increase(kube_pod_container_status_restarts_total[10m]) > 0')
        self.assertEqual(rl.lint_rule(rule(e)), [])

    def test_restart_counter_without_rate_is_an_error(self):
        f = rl.lint_rule(rule("kube_pod_container_status_restarts_total > 3"))
        self.assertEqual(codes(f), ["counter-raw"])
        self.assertEqual(f[0].level, "error")

    def test_counter_inside_increase_is_fine(self):
        self.assertEqual(rl.lint_rule(rule("increase(kube_pod_container_status_restarts_total[30m]) > 3")), [])

    def test_counter_through_rate_in_another_function_is_fine(self):
        self.assertEqual(rl.lint_rule(rule("sum by (pod) (rate(http_requests_total[5m])) > 3")), [])

    def test_bare_total_metric_compared_is_an_error(self):
        self.assertEqual(codes(rl.lint_rule(rule("http_requests_total > 100"))), ["counter-raw"])

    def test_phase_without_owner_join_is_warned(self):
        self.assertEqual(codes(rl.lint_rule(rule('kube_pod_status_phase{phase=~"Pending|Unknown"} > 0'))), ["phase-no-owner"])

    def test_phase_with_owner_join_is_fine(self):
        e = ('sum by (namespace, pod) (max by (namespace, pod) (kube_pod_status_phase{phase=~"Pending|Unknown"}) '
             '* on (namespace, pod) group_left (owner_kind) max by (namespace, pod, owner_kind) (kube_pod_owner{owner_kind!="Job"})) > 0')
        self.assertEqual(rl.lint_rule(rule(e)), [])

    def test_division_without_zero_guard_is_warned(self):
        self.assertEqual(codes(rl.lint_rule(rule("sum(rate(e_total[5m])) / sum(rate(t_total[5m])) > 0.05"))), ["divide-no-guard"])

    def test_division_with_guard_is_fine(self):
        e = "sum(rate(e_total[5m])) / (sum(rate(t_total[5m])) > 0) > 0.05"
        self.assertEqual(rl.lint_rule(rule(e)), [])

    def test_division_by_number_is_fine(self):
        self.assertEqual(rl.lint_rule(rule("x / 1024 > 4")), [])

    def test_unparseable_for_is_an_error(self):
        self.assertEqual(codes(rl.lint_rule(rule("x > 1", for_="later"))), ["bad-for"])

    def test_recording_rules_are_skipped(self):
        self.assertEqual(rl.lint_rule({"record": "a:b", "expr": "rate(x_total[1m])"}), [])

    def test_missing_expr_is_an_error(self):
        self.assertEqual(codes(rl.lint_rule({"alert": "A", "for": "5m"})), ["no-expr"])


class Documents(unittest.TestCase):
    def test_plain_groups_file(self):
        doc = {"groups": [{"name": "g", "rules": [rule("x > 1", for_=None)]}]}
        self.assertEqual(codes(rl.lint_doc(doc)), ["no-for"])

    def test_prometheusrule_crd(self):
        doc = {"kind": "PrometheusRule", "spec": {"groups": [{"name": "g", "rules": [rule("x > 1", for_=None)]}]}}
        self.assertEqual(codes(rl.lint_doc(doc)), ["no-for"])

    def test_finding_names_group_and_alert(self):
        doc = {"groups": [{"name": "grp", "rules": [rule("x > 1", alert="Boom", for_=None)]}]}
        f = rl.lint_doc(doc)[0]
        self.assertEqual((f.group, f.alert), ("grp", "Boom"))

    def test_not_a_rules_document_gives_no_findings(self):
        self.assertEqual(rl.lint_doc({"kind": "ConfigMap"}), [])

    def test_duplicate_alert_names_in_a_file(self):
        doc = {"groups": [{"name": "g", "rules": [rule("x > 1", alert="Same"), rule("y > 1", alert="Same")]}]}
        self.assertEqual(codes(rl.lint_doc(doc)), ["duplicate-alert"])

    def test_kubectl_list_of_prometheusrules(self):
        item = {"kind": "PrometheusRule", "spec": {"groups": [{"name": "g", "rules": [rule("x > 1", alert="InList", for_=None)]}]}}
        f = rl.lint_doc({"kind": "List", "items": [item, {"kind": "ConfigMap"}]})
        self.assertEqual([(x.alert, x.code) for x in f], [("InList", "no-for")])

    def test_two_thousand_rules_lint_in_under_two_seconds(self):
        import time
        rules = [rule(f"sum(rate(m{i}_total[5m])) / sum(rate(n{i}_total[5m])) > 0.1", alert=f"A{i}") for i in range(2000)]
        t = time.time()
        rl.lint_doc({"groups": [{"name": "big", "rules": rules}]})
        self.assertLess(time.time() - t, 2.0)

    def test_text_with_several_documents(self):
        text = "groups:\n- name: a\n  rules:\n  - alert: One\n    expr: x > 1\n---\ngroups:\n- name: b\n  rules:\n  - alert: Two\n    expr: y > 1\n"
        f = rl.lint_text(text)
        self.assertEqual(sorted({x.alert for x in f}), ["One", "Two"])


class Cli(unittest.TestCase):
    def test_exit_code_one_when_an_error_exists(self):
        import io
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as t:
            t.write("groups:\n- name: g\n  rules:\n  - alert: A\n    expr: kube_pod_container_status_restarts_total > 3\n    for: 5m\n")
        try:
            out = io.StringIO()
            self.assertEqual(rl.main([t.name], out=out), 1)
            self.assertIn("counter-raw", out.getvalue())
        finally:
            os.unlink(t.name)

    def test_exit_code_zero_with_only_warnings_unless_strict(self):
        import io
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as t:
            t.write("groups:\n- name: g\n  rules:\n  - alert: A\n    expr: x > 1\n")
        try:
            self.assertEqual(rl.main([t.name], out=io.StringIO()), 0)
            self.assertEqual(rl.main(["--strict", t.name], out=io.StringIO()), 1)
        finally:
            os.unlink(t.name)

    def test_missing_file_is_exit_two(self):
        import io
        self.assertEqual(rl.main(["/nonexistent/rules.yaml"], out=io.StringIO()), 2)

    def test_no_arguments_is_exit_two(self):
        import io
        self.assertEqual(rl.main([], out=io.StringIO()), 2)


if __name__ == "__main__":
    unittest.main()
