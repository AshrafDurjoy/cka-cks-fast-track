"""Unit tests for the bare-metal lab config. Written before the files. Status: not run.

Run: python3 labs/baremetal/tests/test_config.py   (needs PyYAML; skips without it)
"""

import ipaddress
import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def docs(name):
    with open(os.path.join(HERE, name)) as f:
        return [d for d in yaml.safe_load_all(f) if d]


@unittest.skipUnless(yaml, "PyYAML not installed")
class Lima(unittest.TestCase):
    def setUp(self):
        self.vm = docs("lima-node.yaml")[0]

    def test_arm64_ubuntu_and_enough_resources(self):
        self.assertEqual(self.vm["arch"], "aarch64")
        self.assertGreaterEqual(self.vm["cpus"], 2)
        self.assertTrue(str(self.vm["memory"]).endswith("GiB"))

    def test_vms_share_a_network(self):
        nets = [n.get("lima") for n in self.vm.get("networks", [])]
        self.assertIn("user-v2", nets)


@unittest.skipUnless(yaml, "PyYAML not installed")
class MetalLB(unittest.TestCase):
    def setUp(self):
        self.objs = {d["kind"]: d for d in docs("metallb-pool.yaml")}

    def test_pool_is_a_small_private_range(self):
        pool = self.objs["IPAddressPool"]
        self.assertEqual(pool["metadata"]["namespace"], "metallb-system")
        first, last = [ipaddress.ip_address(x.strip()) for x in pool["spec"]["addresses"][0].split("-")]
        self.assertTrue(first.is_private and last.is_private)
        self.assertLessEqual(int(last) - int(first) + 1, 32)

    def test_l2_advertisement_uses_the_pool(self):
        adv = self.objs["L2Advertisement"]
        self.assertIn(self.objs["IPAddressPool"]["metadata"]["name"], adv["spec"]["ipAddressPools"])


if __name__ == "__main__":
    unittest.main()
