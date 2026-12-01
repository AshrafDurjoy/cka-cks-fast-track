"""Tests for the Slurm lab config. Written before slurm.conf and job.sbatch. Status: not run.

Run: python3 ai-infra/slurm/tests/test_slurm.py   (stdlib only)
"""

import os
import re
import unittest

SLURM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def conf_lines(name):
    with open(os.path.join(SLURM, name)) as f:
        return [l.split("#", 1)[0].strip() for l in f if l.split("#", 1)[0].strip()]


def kv(line):
    return dict(p.split("=", 1) for p in line.split())


def expand(hosts):
    """c[1-3] -> [c1, c2, c3]; plain names pass through."""
    m = re.fullmatch(r"(\w+)\[(\d+)-(\d+)\]", hosts)
    if not m:
        return hosts.split(",")
    return [f"{m.group(1)}{i}" for i in range(int(m.group(2)), int(m.group(3)) + 1)]


class SlurmConf(unittest.TestCase):
    def setUp(self):
        self.lines = conf_lines("slurm.conf")
        self.top = {}
        for l in self.lines:
            if not l.startswith(("NodeName=", "PartitionName=")):
                self.top.update(kv(l))

    def test_controller_and_auth(self):
        self.assertEqual(self.top["SlurmctldHost"], "slurmctld")
        self.assertEqual(self.top["AuthType"], "auth/munge")

    def test_two_compute_nodes(self):
        nodes = [kv(l) for l in self.lines if l.startswith("NodeName=")]
        names = [n for d in nodes for n in expand(d["NodeName"])]
        self.assertEqual(names, ["c1", "c2"])

    def test_default_partition_covers_nodes(self):
        parts = [kv(l) for l in self.lines if l.startswith("PartitionName=")]
        default = [p for p in parts if p.get("Default") == "YES"]
        self.assertEqual(len(default), 1)
        self.assertEqual(expand(default[0]["Nodes"]), ["c1", "c2"])

    def test_compose_hostnames_match_nodes(self):
        with open(os.path.join(SLURM, "compose.yaml")) as f:
            text = f.read()
        for host in ("slurmctld", "c1", "c2"):
            self.assertIn(f"hostname: {host}", text)


class Sbatch(unittest.TestCase):
    def test_directives(self):
        with open(os.path.join(SLURM, "job.sbatch")) as f:
            lines = f.read().splitlines()
        self.assertTrue(lines[0].startswith("#!"))
        d = dict(l[len("#SBATCH --"):].split("=", 1) for l in lines if l.startswith("#SBATCH --"))
        self.assertEqual(d["nodes"], "2")
        self.assertEqual(d["ntasks-per-node"], "1")
        self.assertIn("time", d)
        self.assertIn("output", d)


if __name__ == "__main__":
    unittest.main()
