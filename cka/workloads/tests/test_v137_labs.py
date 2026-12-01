"""Unit tests for the three v1.37 labs (07, 08, 09): every lab has the four scripts, uses its own namespace,
and the YAML embedded or shipped parses with the key fields the lesson is about. Status: not run.

Run: python3 cka/workloads/tests/test_v137_labs.py   (needs PyYAML; skips without it)
"""

import os
import re
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = {"07-gang-scheduling-workload-api": "cka-wl-07", "08-hpa-scale-to-zero": "cka-wl-08",
        "09-in-place-resize-sidecar": "cka-wl-09"}


def read(lab, name):
    with open(os.path.join(W, lab, name)) as f:
        return f.read()


def heredoc_yaml(text):
    m = re.search(r"<<'?EOF'?\n(.*?)\nEOF", text, re.S)
    return yaml.safe_load(m.group(1)) if m else None


class Structure(unittest.TestCase):
    def test_four_scripts_and_namespace(self):
        for lab, ns in LABS.items():
            for s in ("setup.sh", "verify.sh", "solution.sh", "reset.sh"):
                self.assertTrue(os.path.isfile(os.path.join(W, lab, s)), f"{lab}/{s}")
            self.assertIn(f"NS={ns}", read(lab, "verify.sh"))
            self.assertIn("## Sources", read(lab, "README.md"))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Content(unittest.TestCase):
    def test_hpa_solution_scales_to_zero_on_external_metric(self):
        hpa = heredoc_yaml(read("08-hpa-scale-to-zero", "solution.sh"))
        self.assertEqual(hpa["spec"]["minReplicas"], 0)
        self.assertEqual(hpa["spec"]["metrics"][0]["type"], "External")

    def test_hpa_setup_starts_on_cpu_with_min_one(self):
        hpa = heredoc_yaml(read("08-hpa-scale-to-zero", "setup.sh"))
        self.assertEqual(hpa["spec"]["minReplicas"], 1)
        self.assertEqual(hpa["spec"]["metrics"][0]["type"], "Resource")

    def test_sidecar_is_native_and_cpu_resize_needs_no_restart(self):
        pod = heredoc_yaml(read("09-in-place-resize-sidecar", "setup.sh"))
        side = pod["spec"]["initContainers"][0]
        self.assertEqual(side["restartPolicy"], "Always")
        self.assertIn({"resourceName": "cpu", "restartPolicy": "NotRequired"}, side["resizePolicy"])
        self.assertEqual(side["resources"]["requests"], side["resources"]["limits"])  # Guaranteed QoS

    def test_resize_uses_the_subresource(self):
        self.assertIn("--subresource resize", read("09-in-place-resize-sidecar", "solution.sh"))

    def test_gang_pods_need_more_than_cluster_has(self):
        pod = yaml.safe_load(read("07-gang-scheduling-workload-api", "pod.tmpl.yaml").replace("${NAME}", "x"))
        self.assertEqual(pod["spec"]["containers"][0]["resources"]["limits"]["nvidia.com/gpu"], 4)
        self.assertIn('"value":"4"', read("07-gang-scheduling-workload-api", "setup.sh"))  # 2 nodes x 4 GPUs


if __name__ == "__main__":
    unittest.main()
