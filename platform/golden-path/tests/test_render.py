"""Tests for render.py and the Crossplane team-space API. Written before both. Status: not run.

Run: python3 platform/golden-path/tests/test_render.py   (YAML tests skip without PyYAML)
"""

import os
import sys
import tempfile
import time
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

GP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GP)
import render  # noqa: E402

VALUES = {"name": "orders", "team": "group:payments", "costCentre": "cc-104"}


def load(rel):
    with open(os.path.join(GP, rel)) as f:
        return list(yaml.safe_load_all(f))


class Render(unittest.TestCase):
    def test_values_replaced(self):
        self.assertEqual(render.render("n=${{ values.name }} t=${{values.team}}", VALUES), "n=orders t=group:payments")

    def test_quoted_literal_kept_for_github_expressions(self):
        self.assertEqual(render.render("${{ '${{ github.sha }}' }}", VALUES), "${{ github.sha }}")

    def test_unknown_value_is_an_error(self):
        with self.assertRaises(KeyError):
            render.render("${{ values.missing }}", VALUES)

    def test_tree_has_no_placeholders_left(self):
        with tempfile.TemporaryDirectory() as out:
            files = render.render_tree(os.path.join(GP, "skeleton"), out, VALUES)
            self.assertGreaterEqual(len(files), 5)
            for rel in files:
                with open(os.path.join(out, rel)) as f:
                    self.assertNotIn("values.", f.read(), rel)

    @unittest.skipUnless(yaml, "PyYAML not installed")
    def test_rendered_app_parses_into_five_objects(self):
        with tempfile.TemporaryDirectory() as out:
            render.render_tree(os.path.join(GP, "skeleton"), out, VALUES)
            with open(os.path.join(out, "deploy/app.yaml")) as f:
                docs = list(yaml.safe_load_all(f))
        kinds = [d["kind"] for d in docs]
        self.assertEqual(kinds, ["Namespace", "ResourceQuota", "NetworkPolicy", "Deployment", "Service"])
        labels = docs[3]["spec"]["template"]["metadata"]["labels"]
        self.assertEqual(labels, {"app": "orders", "team": "group:payments", "cost-centre": "cc-104"})
        self.assertTrue(all(d["metadata"].get("namespace", "orders") == "orders" for d in docs[1:]))

    def test_performance_render_skeleton_50_times_under_1s(self):
        t = time.perf_counter()
        with tempfile.TemporaryDirectory() as out:
            for _ in range(50):
                render.render_tree(os.path.join(GP, "skeleton"), out, VALUES)
        self.assertLess(time.perf_counter() - t, 1.0)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Crossplane(unittest.TestCase):
    def test_xrd_is_v2_and_cluster_scoped(self):
        (xrd,) = load("crossplane/xrd.yaml")
        self.assertEqual(xrd["apiVersion"], "apiextensions.crossplane.io/v2")
        # a namespaced XR can only compose resources in its own namespace, so it cannot create one
        self.assertEqual(xrd["spec"]["scope"], "Cluster")
        props = xrd["spec"]["versions"][0]["schema"]["openAPIV3Schema"]["properties"]["spec"]
        self.assertTrue({"team", "costCentre", "cpu"} <= set(props["required"]))

    def test_composition_pipeline_makes_three_objects(self):
        (comp,) = load("crossplane/composition.yaml")
        self.assertEqual(comp["spec"]["mode"], "Pipeline")
        step = comp["spec"]["pipeline"][0]
        self.assertEqual(step["functionRef"]["name"], "function-patch-and-transform")
        res = step["input"]["resources"]
        self.assertEqual({r["base"]["kind"] for r in res}, {"Namespace", "ResourceQuota", "NetworkPolicy"})
        for r in res:
            targets = {p["toFieldPath"] for p in r["patches"]}
            want = "metadata.name" if r["base"]["kind"] == "Namespace" else "metadata.namespace"
            self.assertIn(want, targets, r["name"])

    def test_example_matches_xrd(self):
        (xr,) = load("crossplane/example-teamspace.yaml")
        (xrd,) = load("crossplane/xrd.yaml")
        self.assertEqual(xr["kind"], xrd["spec"]["names"]["kind"])
        self.assertEqual(xr["apiVersion"], xrd["spec"]["group"] + "/" + xrd["spec"]["versions"][0]["name"])


if __name__ == "__main__":
    unittest.main()
