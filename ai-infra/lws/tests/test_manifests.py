"""YAML tests for the LWS lab manifests. Written before them. Status: not run.

Run: python3 ai-infra/lws/tests/test_manifests.py   (skips without PyYAML)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(HERE, name)) as f:
        (d,) = list(yaml.safe_load_all(f))
    return d


@unittest.skipUnless(yaml, "PyYAML not installed")
class Manifests(unittest.TestCase):
    def test_lws_group_shape(self):
        d = load("lws.yaml")
        t = d["spec"]["leaderWorkerTemplate"]
        self.assertEqual((d["spec"]["replicas"], t["size"]), (2, 2))
        self.assertEqual(t["restartPolicy"], "RecreateGroupOnPodRestart")
        self.assertEqual(d["metadata"]["namespace"], "lws-lab")
        for tmpl in (t["leaderTemplate"], t["workerTemplate"]):
            c = tmpl["spec"]["containers"][0]
            self.assertIn("limits", c["resources"])
            self.assertNotIn(":latest", c["image"])

    def test_ds_has_prefill_and_decode_scaled_separately(self):
        roles = {r["name"]: r["replicas"] for r in load("disaggregatedset.yaml")["spec"]["roles"]}
        self.assertEqual(set(roles), {"prefill", "decode"})
        self.assertNotEqual(roles["prefill"], roles["decode"])


if __name__ == "__main__":
    unittest.main()
