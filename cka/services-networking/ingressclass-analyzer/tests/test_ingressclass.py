#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import ingressclass_analyzer as m

class TestIngressClass(unittest.TestCase):
    def test_default_detection(self):
        ic = {"metadata": {"annotations": {"ingressclass.kubernetes.io/is-default-class": "true"}}}
        self.assertTrue(m.is_default_ingressclass(ic))
    def test_controller(self):
        ic = {"spec": {"controller": "k8s.io/ingress-nginx"}}
        self.assertEqual(m.get_controller(ic), "k8s.io/ingress-nginx")
    def test_diagnosis(self):
        d = m.diagnose_ingressclass_issue("no matching ingressclass")
        self.assertEqual(d["issue"], "no_matching_class")

if __name__ == "__main__": unittest.main()
