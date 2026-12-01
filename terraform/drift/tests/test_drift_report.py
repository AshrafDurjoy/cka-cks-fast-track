"""Tests for drift_report.py: sort `terraform show -json <plan>` output into drift, intended changes and dangerous changes.
Written before the code. Status: run on the work Mac with fixture plan JSON.

Checked against the Terraform JSON format page (developer.hashicorp.com/terraform/internals/json-format, opened, partly
truncated): resource_changes[].change.actions is one of no-op, create, read, update, delete, [delete, create] or
[create, delete] (the last two are replace); resource_drift uses the same structure as resource_changes; action_reason
and replace_paths exist on a change. Also checked by running terraform v1.12.2 here with the built-in terraform_data provider (no download): a real plan JSON has
top-level address, type, name, mode, provider_name and change.actions; fake/real-*.json are those real plans.

Run: python3 terraform/drift/tests/test_drift_report.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import drift_report as dr  # noqa: E402


def rc(address, rtype, actions, before=None, after=None, reason=None, replace_paths=None, before_sensitive=None, after_sensitive=None):
    ch = {"actions": actions, "before": before, "after": after}
    if reason:
        ch["action_reason"] = reason
    if replace_paths:
        ch["replace_paths"] = replace_paths
    if before_sensitive is not None:
        ch["before_sensitive"] = before_sensitive
    if after_sensitive is not None:
        ch["after_sensitive"] = after_sensitive
    return {"address": address, "type": rtype, "name": address.split(".")[-1], "change": ch}


def plan(changes=(), drift=()):
    return {"format_version": "1.2", "resource_changes": list(changes), "resource_drift": list(drift)}


class TestActions(unittest.TestCase):
    def test_action_words(self):
        self.assertEqual(dr.action_of(["no-op"]), "no-op")
        self.assertEqual(dr.action_of(["create"]), "create")
        self.assertEqual(dr.action_of(["update"]), "update")
        self.assertEqual(dr.action_of(["delete"]), "delete")
        self.assertEqual(dr.action_of(["delete", "create"]), "replace")
        self.assertEqual(dr.action_of(["create", "delete"]), "replace")
        self.assertEqual(dr.action_of(["read"]), "read")

    def test_unknown_action_is_reported_not_guessed(self):
        self.assertEqual(dr.action_of(["teleport"]), "unknown")


class TestClassify(unittest.TestCase):
    def test_clean_plan(self):
        self.assertEqual(dr.analyse(plan([rc("aws_vpc.main", "aws_vpc", ["no-op"], {"a": 1}, {"a": 1})]))["entries"], [])

    def test_intended_update_is_listed_as_change(self):
        a = dr.analyse(plan([rc("aws_instance.web", "aws_instance", ["update"], {"type": "t3.small"}, {"type": "t3.medium"})]))
        self.assertEqual([(e["kind"], e["action"]) for e in a["entries"]], [("change", "update")])
        self.assertEqual(a["entries"][0]["attributes"], ["type"])

    def test_drift_section_is_listed_as_drift(self):
        a = dr.analyse(plan(drift=[rc("aws_security_group.web", "aws_security_group", ["update"], {"ingress": []}, {"ingress": ["0.0.0.0/0"]})]))
        self.assertEqual([(e["kind"], e["action"]) for e in a["entries"]], [("drift", "update")])
        self.assertEqual(a["exit_code"], 1)

    def test_drift_that_the_plan_will_revert_is_marked(self):
        sg = ("aws_security_group.web", "aws_security_group")
        a = dr.analyse(plan(changes=[rc(*sg, ["update"], {"ingress": ["0.0.0.0/0"]}, {"ingress": []})],
                            drift=[rc(*sg, ["update"], {"ingress": []}, {"ingress": ["0.0.0.0/0"]})]))
        d = [e for e in a["entries"] if e["kind"] == "drift"][0]
        self.assertTrue(d["will_be_reverted"])

    def test_deleting_a_stateful_resource_is_danger(self):
        a = dr.analyse(plan([rc("aws_db_instance.main", "aws_db_instance", ["delete"], {"id": "x"}, None)]))
        self.assertEqual(a["entries"][0]["severity"], "danger")
        self.assertEqual(a["exit_code"], 2)

    def test_replacing_a_stateful_resource_is_danger_with_reason(self):
        a = dr.analyse(plan([rc("aws_s3_bucket.data", "aws_s3_bucket", ["delete", "create"], {"bucket": "a"}, {"bucket": "b"},
                                reason="replace_because_cannot_update", replace_paths=[["bucket"]])]))
        e = a["entries"][0]
        self.assertEqual((e["action"], e["severity"]), ("replace", "danger"))
        self.assertIn("replace_because_cannot_update", e["reason"])
        self.assertEqual(e["replace_paths"], ["bucket"])

    def test_deleting_a_stateless_resource_is_a_warning(self):
        a = dr.analyse(plan([rc("aws_security_group_rule.x", "aws_security_group_rule", ["delete"], {"a": 1}, None)]))
        self.assertEqual(a["entries"][0]["severity"], "warn")
        self.assertEqual(a["exit_code"], 0)

    def test_create_and_read_do_not_raise_the_exit_code(self):
        a = dr.analyse(plan([rc("aws_vpc.n", "aws_vpc", ["create"], None, {"a": 1}), rc("data.aws_ami.x", "aws_ami", ["read"], None, {})]))
        self.assertEqual(a["exit_code"], 0)

    def test_danger_beats_drift_in_the_exit_code(self):
        a = dr.analyse(plan([rc("aws_db_instance.m", "aws_db_instance", ["delete"], {"a": 1}, None)],
                            [rc("aws_vpc.v", "aws_vpc", ["update"], {"a": 1}, {"a": 2})]))
        self.assertEqual(a["exit_code"], 2)

    def test_extra_stateful_types_can_be_added(self):
        a = dr.analyse(plan([rc("custom_thing.x", "custom_thing", ["delete"], {"a": 1}, None)]), extra_stateful={"custom_thing"})
        self.assertEqual(a["entries"][0]["severity"], "danger")


class TestRealPlans(unittest.TestCase):
    def load(self, name):
        with open(os.path.join(HERE, "fake", name)) as f:
            return json.load(f)

    def test_real_update_plan(self):
        a = dr.analyse(self.load("real-update.json"))
        self.assertEqual([(e["kind"], e["action"], e["address"]) for e in a["entries"]], [("change", "update", "terraform_data.a")])
        self.assertEqual(a["exit_code"], 0)

    def test_real_replace_plan_names_the_path(self):
        e = dr.analyse(self.load("real-replace.json"))["entries"][0]
        self.assertEqual((e["action"], e["replace_paths"]), ("replace", ["triggers_replace"]))
        self.assertEqual(e["severity"], "warn")  # terraform_data is not stateful

    def test_real_replace_is_danger_when_the_type_is_marked_stateful(self):
        a = dr.analyse(self.load("real-replace.json"), extra_stateful={"terraform_data"})
        self.assertEqual(a["exit_code"], 2)

    def test_real_plans_hold_no_local_paths(self):
        for n in ("real-update.json", "real-replace.json"):
            with open(os.path.join(HERE, "fake", n)) as f:
                self.assertNotIn(os.path.expanduser("~"), f.read())


class TestSecrets(unittest.TestCase):
    def test_values_never_appear_only_attribute_names(self):
        p = plan(drift=[rc("aws_db_instance.m", "aws_db_instance", ["update"], {"password": "hunter2-old", "size": 10},
                           {"password": "hunter2-new", "size": 20})])
        text, _ = dr.report(p)
        self.assertNotIn("hunter2", text)
        self.assertIn("password", text)
        self.assertIn("size", text)

    def test_sensitive_attribute_names_are_masked(self):
        p = plan([rc("aws_db_instance.m", "aws_db_instance", ["update"], {"password": "a", "size": 1}, {"password": "b", "size": 2},
                     before_sensitive={"password": True}, after_sensitive={"password": True})])
        e = dr.analyse(p)["entries"][0]
        self.assertEqual(e["attributes"], ["(sensitive)", "size"])


class TestReport(unittest.TestCase):
    def test_clean_report(self):
        text, code = dr.report(plan())
        self.assertIn("No drift", text)
        self.assertEqual(code, 0)

    def test_report_groups_and_has_no_em_dash(self):
        p = plan([rc("aws_db_instance.m", "aws_db_instance", ["delete"], {"a": 1}, None)], [rc("aws_vpc.v", "aws_vpc", ["update"], {"a": 1}, {"a": 2})])
        text, code = dr.report(p)
        self.assertEqual(code, 2)
        self.assertIn("DANGER", text)
        self.assertIn("DRIFT", text)
        self.assertIn("aws_db_instance.m", text)
        self.assertNotIn("\u2014", text)

    def test_bad_input_raises(self):
        for bad in ([], "x", {"unrelated": 1}):
            with self.assertRaises(ValueError):
                dr.analyse(bad)


class TestPerf(unittest.TestCase):
    def test_20000_resources_under_a_second(self):
        ch = [rc(f"aws_instance.i{i}", "aws_instance", ["update"] if i % 2 else ["no-op"], {"a": i}, {"a": i + 1 if i % 2 else i}) for i in range(20000)]
        t = time.time()
        dr.analyse(plan(ch))
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
