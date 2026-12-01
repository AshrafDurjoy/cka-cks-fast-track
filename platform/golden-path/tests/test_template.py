"""Unit tests for the golden-path template and its skeleton. Written before both. Status: not run.

Run: python3 platform/golden-path/tests/test_template.py   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

GP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKEL = os.path.join(GP, "skeleton")
REQUIRED_FILES = ["catalog-info.yaml", "Dockerfile", "deploy/app.yaml", "ci/ci.yaml", "deploy/argocd-app.yaml"]


def read(rel):
    with open(os.path.join(SKEL, rel)) as f:
        return f.read()


@unittest.skipUnless(yaml, "PyYAML not installed")
class Template(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(GP, "template.yaml")) as f:
            self.t = yaml.safe_load(f)

    def test_kind_and_api(self):
        self.assertEqual(self.t["apiVersion"], "scaffolder.backstage.io/v1beta3")
        self.assertEqual(self.t["kind"], "Template")

    def test_required_parameters(self):
        required = set()
        for page in self.t["spec"]["parameters"]:
            required |= set(page.get("required", []))
        self.assertTrue({"name", "team", "costCentre"} <= required)

    def test_name_is_a_dns_label(self):
        props = {k: v for p in self.t["spec"]["parameters"] for k, v in p["properties"].items()}
        self.assertIn("^[a-z0-9]", props["name"]["pattern"])

    def test_steps_fetch_publish_register_in_order(self):
        actions = [s["action"] for s in self.t["spec"]["steps"]]
        self.assertEqual(actions, ["fetch:template", "publish:github", "catalog:register"])


class Skeleton(unittest.TestCase):
    def test_files_exist(self):
        for rel in REQUIRED_FILES:
            self.assertTrue(os.path.isfile(os.path.join(SKEL, rel)), rel)

    def test_values_are_templated_everywhere_they_matter(self):
        for rel in ("catalog-info.yaml", "deploy/app.yaml", "deploy/argocd-app.yaml"):
            self.assertIn("${{ values.name }}", read(rel), rel)
        self.assertIn("${{ values.team }}", read("catalog-info.yaml"))
        self.assertIn("${{ values.costCentre }}", read("deploy/app.yaml"))

    def test_guardrails_baked_in(self):
        app = read("deploy/app.yaml")
        for want in ("runAsNonRoot: true", "readOnlyRootFilesystem: true", "drop: [\"ALL\"]",
                     "readinessProbe", "resources:", "team: ${{ values.team }}", "cost-centre:"):
            self.assertIn(want, app)
        ci = read("ci/ci.yaml")
        for want in ("trivy", "cosign sign", "id-token: write"):
            self.assertIn(want, ci)
        self.assertNotIn(":latest", read("Dockerfile") + app)

    def test_catalog_entry_has_owner_and_lifecycle(self):
        c = read("catalog-info.yaml")
        self.assertIn("owner: ${{ values.team }}", c)
        self.assertIn("lifecycle:", c)


if __name__ == "__main__":
    unittest.main()
