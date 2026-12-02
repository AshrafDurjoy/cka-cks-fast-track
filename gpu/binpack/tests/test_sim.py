"""Unit tests for the GPU placement simulator. Written before sim.py. Status: not run.

Run: python3 gpu/binpack/tests/test_sim.py   (stdlib only)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sim  # noqa: E402


class Placement(unittest.TestCase):
    def test_spread_picks_emptiest_node(self):
        nodes = [sim.Node("a", 8, used=4), sim.Node("b", 8, used=0)]
        self.assertEqual(sim.choose(nodes, 2, "spread").name, "b")

    def test_pack_picks_fullest_node_that_fits(self):
        nodes = [sim.Node("a", 8, used=4), sim.Node("b", 8, used=0), sim.Node("c", 8, used=7)]
        self.assertEqual(sim.choose(nodes, 2, "pack").name, "a")  # c has only 1 free

    def test_no_node_fits(self):
        self.assertIsNone(sim.choose([sim.Node("a", 8, used=7)], 2, "pack"))

    def test_unknown_policy_rejected(self):
        with self.assertRaises(ValueError):
            sim.choose([sim.Node("a", 8)], 1, "random")


class Fragmentation(unittest.TestCase):
    """The case from the Kueue docs: 8 GPUs free in total, split 4 and 4, so an 8-GPU pod cannot run."""

    def test_spread_fragments_and_blocks_big_job(self):
        r = sim.run(nodes=2, gpus_per_node=8, jobs=[4, 4, 8], policy="spread")
        self.assertEqual(r["placed"], 2)
        self.assertEqual(r["waiting"], [8])
        self.assertEqual(r["free_total"], 8)
        self.assertEqual(r["largest_free_block"], 4)

    def test_pack_leaves_a_whole_node_for_the_big_job(self):
        r = sim.run(nodes=2, gpus_per_node=8, jobs=[4, 4, 8], policy="pack")
        self.assertEqual(r["placed"], 3)
        self.assertEqual(r["waiting"], [])

    def test_fragmented_gpus_metric(self):
        # Free GPUs on nodes that cannot fit the largest waiting job are fragmented.
        r = sim.run(nodes=3, gpus_per_node=8, jobs=[2, 2, 2, 8, 8], policy="spread")
        self.assertEqual(r["waiting"], [8, 8])
        self.assertEqual(r["fragmented"], 18)

    def test_mixed_workload_pack_never_worse(self):
        jobs = [1, 2, 1, 4, 8, 2, 1, 4, 8, 1]
        spread = sim.run(nodes=4, gpus_per_node=8, jobs=jobs, policy="spread")
        pack = sim.run(nodes=4, gpus_per_node=8, jobs=jobs, policy="pack")
        self.assertGreaterEqual(pack["placed"], spread["placed"])


class Report(unittest.TestCase):
    def test_compare_table_has_both_policies(self):
        text = sim.compare(nodes=2, gpus_per_node=8, jobs=[4, 4, 8])
        self.assertIn("spread", text)
        self.assertIn("pack", text)
        self.assertIn("waiting", text)


if __name__ == "__main__":
    unittest.main()
