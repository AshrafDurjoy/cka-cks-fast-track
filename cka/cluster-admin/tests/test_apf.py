"""Unit tests for scenario 09 (APF). Written before the scenario files. Status: not run.

Run: python3 cka/cluster-admin/tests/test_apf.py   (skips without PyYAML)
"""

import os
import re
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "09-api-priority-fairness")


def heredoc_yaml(path):
    with open(path) as f:
        body = re.search(r"<<'EOF'\n(.*?)\nEOF", f.read(), re.S).group(1)
    return list(yaml.safe_load_all(body))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Apf(unittest.TestCase):
    def test_solution_objects(self):
        docs = {d["kind"]: d for d in heredoc_yaml(os.path.join(D, "solution.sh"))}
        plc, fs = docs["PriorityLevelConfiguration"], docs["FlowSchema"]
        self.assertEqual(plc["apiVersion"], "flowcontrol.apiserver.k8s.io/v1")
        self.assertEqual(plc["spec"]["type"], "Limited")
        self.assertLessEqual(plc["spec"]["limited"]["nominalConcurrencyShares"], 5)
        self.assertEqual(plc["spec"]["limited"]["limitResponse"]["type"], "Queue")
        self.assertEqual(fs["spec"]["priorityLevelConfiguration"]["name"], plc["metadata"]["name"])
        self.assertLess(fs["spec"]["matchingPrecedence"], 9000)
        self.assertEqual(fs["spec"]["distinguisherMethod"]["type"], "ByUser")
        sa = fs["spec"]["rules"][0]["subjects"][0]["serviceAccount"]
        self.assertEqual((sa["name"], sa["namespace"]), ("noisy", "cka-ca-09"))

    def test_noisy_client_has_only_list_pods(self):
        with open(os.path.join(D, "noisy.yaml")) as f:
            docs = list(yaml.safe_load_all(f))
        (role,) = [d for d in docs if d["kind"] == "Role"]
        self.assertEqual(role["rules"], [{"apiGroups": [""], "resources": ["pods"], "verbs": ["list"]}])
        (dep,) = [d for d in docs if d["kind"] == "Deployment"]
        c = dep["spec"]["template"]["spec"]["containers"][0]
        self.assertNotIn(":latest", c["image"])
        self.assertIn("limits", c["resources"])

    def test_reset_removes_cluster_scoped_objects(self):
        with open(os.path.join(D, "reset.sh")) as f:
            body = f.read()
        for want in ("flowschema noisy", "prioritylevelconfiguration noisy-low", "ns cka-ca-09"):
            self.assertIn(want, body)


if __name__ == "__main__":
    unittest.main()
