#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import storageclass_analyzer as m

class TestStorageClass(unittest.TestCase):
    def test_default_detection(self):
        sc = {"metadata": {"annotations": {"storageclass.kubernetes.io/is-default-class": "true"}}}
        self.assertTrue(m.is_default_storageclass(sc))
    def test_provisioner(self):
        sc = {"provisioner": "kubernetes.io/aws-ebs"}
        self.assertEqual(m.get_provisioner(sc), "kubernetes.io/aws-ebs")
    def test_reclaim_policy(self):
        sc = {"reclaimPolicy": "Retain"}
        self.assertEqual(m.get_reclaim_policy(sc), "Retain")

if __name__ == "__main__": unittest.main()
