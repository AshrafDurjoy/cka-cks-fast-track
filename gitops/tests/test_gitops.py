"""Tests for the GitHub Actions Terraform workflow template and the Argo CD manifests.
Written before the files. Status: not run.

Run: python3 -m unittest discover -s gitops/tests -t .   (needs PyYAML; skips without it)
"""

import glob
import os
import re
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOW = os.path.join(ROOT, "github-actions", "terraform-eks-lab.yml")


def load(path):
    with open(path) as f:
        return yaml.safe_load(f)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Workflow(unittest.TestCase):
    def setUp(self):
        self.wf = load(WORKFLOW)
        # PyYAML (YAML 1.1) reads the key "on" as True.
        self.on = self.wf.get("on", self.wf.get(True))
        with open(WORKFLOW) as f:
            self.text = f.read()

    def test_oidc_permissions_only(self):
        self.assertEqual(self.wf["permissions"]["id-token"], "write")
        self.assertEqual(self.wf["permissions"]["contents"], "read")

    def test_no_stored_aws_keys(self):
        self.assertNotRegex(self.text, r"AWS_ACCESS_KEY_ID|AWS_SECRET_ACCESS_KEY|aws-access-key-id")
        self.assertIn("role-to-assume", self.text)

    def test_triggers(self):
        self.assertIn("pull_request", self.on)
        self.assertEqual(self.on["push"]["branches"], ["main"])
        for trigger in ("pull_request", "push"):
            self.assertIn("terraform/eks-lab/**", self.on[trigger]["paths"])

    def test_plan_then_apply(self):
        jobs = self.wf["jobs"]
        self.assertIn("plan", jobs)
        self.assertEqual(jobs["apply"]["needs"], "plan")

    def test_apply_only_on_main_push_with_environment(self):
        apply = self.wf["jobs"]["apply"]
        self.assertIn("github.event_name == 'push'", apply["if"])
        self.assertIn("github.ref == 'refs/heads/main'", apply["if"])
        self.assertEqual(apply["environment"], "sandbox")

    def test_plan_and_apply_use_different_roles(self):
        self.assertIn("vars.AWS_PLAN_ROLE_ARN", self.text)
        self.assertIn("vars.AWS_APPLY_ROLE_ARN", self.text)

    def test_every_action_is_pinned(self):
        for uses in re.findall(r"uses:\s*(\S+)", self.text):
            self.assertRegex(uses, r"@(v\d+|[0-9a-f]{40})$", uses)

    def test_refuses_without_remote_backend(self):
        self.assertIn('backend "s3"', self.text)

    def test_apply_uses_the_reviewed_plan(self):
        steps = " ".join(str(s.get("run", "")) for s in self.wf["jobs"]["apply"]["steps"])
        self.assertIn("terraform apply", steps)
        self.assertIn("tfplan", steps)


@unittest.skipUnless(yaml, "PyYAML not installed")
class ArgoManifests(unittest.TestCase):
    def apps(self):
        out = []
        for path in glob.glob(os.path.join(ROOT, "argocd", "*.yaml")) + glob.glob(os.path.join(ROOT, "apps", "*.yaml")):
            d = load(path)
            if d and d.get("kind") == "Application":
                out.append((os.path.basename(path), d))
        return out

    def test_root_and_demo_apps_exist(self):
        names = {d["metadata"]["name"] for _, d in self.apps()}
        self.assertIn("root", names)
        self.assertIn("demo-web", names)

    def test_every_app_pins_a_revision_and_namespace(self):
        for name, d in self.apps():
            with self.subTest(file=name):
                self.assertEqual(d["metadata"]["namespace"], "argocd")
                self.assertEqual(d["spec"]["source"]["targetRevision"], "main")
                self.assertTrue(d["spec"]["destination"]["namespace"])

    def test_demo_app_self_heals_and_prunes(self):
        demo = {d["metadata"]["name"]: d for _, d in self.apps()}["demo-web"]
        auto = demo["spec"]["syncPolicy"]["automated"]
        self.assertTrue(auto["prune"])
        self.assertTrue(auto["selfHeal"])

    def test_workload_images_are_pinned(self):
        for path in glob.glob(os.path.join(ROOT, "workloads", "**", "*.yaml"), recursive=True):
            with open(path) as f:
                for img in re.findall(r"image:\s*(\S+)", f.read()):
                    self.assertRegex(img, r":[0-9][\w.-]*$", f"{path}: {img}")


if __name__ == "__main__":
    unittest.main()
