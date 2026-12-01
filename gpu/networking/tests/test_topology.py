"""Tests for the placement and NIC checker. Written before topology_check.py. Status: not run.

Run: python3 gpu/networking/tests/test_topology.py   (stdlib only)
"""

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import topology_check as tc  # noqa: E402

with open(os.path.join(HERE, "fake-nodes.json")) as f:
    NODES = json.load(f)


class Check(unittest.TestCase):
    def test_clean_job_in_one_rack(self):
        self.assertEqual(tc.check({"r0": "gpu-a1", "r1": "gpu-a2"}, NODES, nic_gbps=400, same_rack=True), [])

    def test_job_across_racks_flagged(self):
        issues = tc.check({"r0": "gpu-a1", "r1": "gpu-b1"}, NODES, nic_gbps=400, same_rack=True)
        self.assertTrue(any("2 racks" in i for i in issues))

    def test_slow_nic_flagged_even_when_rack_ok(self):
        issues = tc.check({"r0": "gpu-a1", "r1": "gpu-a3"}, NODES, nic_gbps=400, same_rack=False)
        self.assertEqual(issues, ["gpu-a3: NIC 100 Gb/s below spec 400 Gb/s (link trained down? check ethtool and cables)"])

    def test_unknown_node(self):
        self.assertEqual(tc.check({"r0": "nope"}, NODES, nic_gbps=400), ["nope: not in node list"])


if __name__ == "__main__":
    unittest.main()
