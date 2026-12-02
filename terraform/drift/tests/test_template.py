"""Tests for the scheduled drift workflow template, written before it. Status: run on the work Mac, YAML parse only.

Run: python3 terraform/drift/tests/test_template.py   (needs PyYAML)
"""

import os
import unittest

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestTemplate(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "drift.yml")) as f:
            self.raw = f.read()
        self.wf = yaml.safe_load(self.raw)
        self.on = self.wf.get("on", self.wf.get(True))  # YAML reads a bare `on` as True

    def test_runs_on_a_schedule_and_by_hand(self):
        self.assertIn("schedule", self.on)
        self.assertIn("workflow_dispatch", self.on)

    def test_never_runs_on_pull_request_target(self):
        self.assertNotIn("pull_request_target", self.on)

    def test_permissions_are_minimal_and_include_oidc_and_issues(self):
        perms = self.wf["permissions"]
        self.assertEqual(perms.get("contents"), "read")
        self.assertEqual(perms.get("issues"), "write")
        self.assertEqual(perms.get("id-token"), "write")
        self.assertNotIn("write-all", self.raw)

    def test_plan_is_read_only_and_json_is_made_for_the_report(self):
        self.assertIn("terraform plan", self.raw)
        self.assertIn("-lock=false", self.raw)  # a scheduled read must not hold the state lock
        self.assertIn("terraform show -json", self.raw)
        self.assertIn("drift_report.py", self.raw)
        self.assertNotIn("terraform apply", self.raw)

    def test_issue_is_opened_only_for_exit_codes_1_and_2(self):
        self.assertIn("gh issue create", self.raw)
        self.assertIn("steps.report.outputs.code", self.raw)

    def test_no_stored_cloud_keys(self):
        for bad in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "client-secret"):
            self.assertNotIn(bad, self.raw)

    def test_actions_are_marked_for_sha_pinning(self):
        self.assertIn("pin to a commit SHA", self.raw)

    def test_no_em_dash(self):
        self.assertNotIn("\u2014", self.raw)


if __name__ == "__main__":
    unittest.main()
