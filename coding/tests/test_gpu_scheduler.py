"""Tests for the object-oriented GPU-aware scheduler (interview question reported for Together AI,
sweep cycle 7). Written before gpu_scheduler.py. Status: not run.

Run: python3 -m unittest coding.tests.test_gpu_scheduler
Practice: python3 coding/blank.py gpu_scheduler && CODING_PRACTICE=1 python3 -m unittest coding.tests.test_gpu_scheduler
"""

import unittest

from coding.tests._load import load

gs = load("gpu_scheduler")


class Basics(unittest.TestCase):
    def setUp(self):
        self.c = gs.Cluster()
        self.c.add_node("n1", gpus=8)
        self.c.add_node("n2", gpus=4)

    def test_best_fit_prefers_the_tightest_node(self):
        self.assertEqual(self.c.submit(gs.Pod("a", gpus=4)), "n2")  # n2 is left with 0, n1 stays whole
        self.assertEqual(self.c.submit(gs.Pod("b", gpus=8)), "n1")

    def test_unschedulable_says_why(self):
        with self.assertRaises(gs.Unschedulable) as cm:
            self.c.submit(gs.Pod("huge", gpus=16))
        self.assertIn("16", str(cm.exception))

    def test_duplicate_names_rejected(self):
        self.c.submit(gs.Pod("a", gpus=1))
        with self.assertRaises(ValueError):
            self.c.submit(gs.Pod("a", gpus=1))

    def test_finish_releases_gpus(self):
        self.c.submit(gs.Pod("a", gpus=8))
        self.c.finish("a")
        self.assertEqual(self.c.free("n1"), 8)

    def test_utilisation(self):
        self.c.submit(gs.Pod("a", gpus=6))
        self.assertEqual(self.c.utilisation(), {"n1": 6 / 8, "n2": 0.0})

    def test_zero_gpu_pod_rejected(self):
        with self.assertRaises(ValueError):
            gs.Pod("cpu", gpus=0)


class Priority(unittest.TestCase):
    def setUp(self):
        self.c = gs.Cluster()
        self.c.add_node("n1", gpus=8)

    def test_high_priority_evicts_the_fewest_low_priority_pods(self):
        self.c.submit(gs.Pod("low-a", gpus=2, priority=1))
        self.c.submit(gs.Pod("low-b", gpus=6, priority=1))
        evicted = []
        node = self.c.submit(gs.Pod("urgent", gpus=6, priority=10), on_evict=evicted.append)
        self.assertEqual(node, "n1")
        self.assertEqual(evicted, ["low-b"])  # one eviction is enough
        self.assertIn("low-a", self.c.running("n1"))

    def test_equal_priority_never_evicts(self):
        self.c.submit(gs.Pod("a", gpus=8, priority=5))
        with self.assertRaises(gs.Unschedulable):
            self.c.submit(gs.Pod("b", gpus=1, priority=5))

    def test_eviction_only_if_it_actually_frees_enough(self):
        self.c.submit(gs.Pod("high", gpus=6, priority=9))
        self.c.submit(gs.Pod("low", gpus=2, priority=1))
        with self.assertRaises(gs.Unschedulable):
            self.c.submit(gs.Pod("mid", gpus=4, priority=5))
        self.assertIn("low", self.c.running("n1"))  # nothing evicted for no gain


if __name__ == "__main__":
    unittest.main()
