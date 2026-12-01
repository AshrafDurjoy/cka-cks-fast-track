"""Tests for the teaching Raft model. Written before raft.py. Status: not run.

Run: python3 -m unittest discover -s distsys/tests -t distsys
"""

import unittest

from raft import Cluster, fault_tolerance, quorum


class Quorum(unittest.TestCase):
    def test_quorum_and_fault_tolerance(self):
        self.assertEqual([quorum(n) for n in (1, 3, 4, 5, 7)], [1, 2, 3, 3, 4])
        self.assertEqual([fault_tolerance(n) for n in (3, 4, 5)], [1, 1, 2])


class Election(unittest.TestCase):
    def test_leader_elected_when_all_connected(self):
        c = Cluster(3)
        self.assertTrue(c.elect(0))
        self.assertEqual(c.leader(), 0)
        self.assertEqual(c.nodes[1].term, 1)

    def test_no_leader_without_a_majority(self):
        c = Cluster(5)
        c.partition({0, 1}, {2, 3, 4})
        self.assertFalse(c.elect(0))
        self.assertIsNone(c.leader())

    def test_one_vote_per_term(self):
        c = Cluster(3)
        self.assertTrue(c.elect(0))
        # node 1 bumps its term and asks; node 2 has not voted in term 2 yet, so 1 can win
        self.assertTrue(c.elect(1))
        self.assertEqual(c.leader(), 1)

    def test_stale_log_cannot_win(self):
        c = Cluster(5)
        c.elect(0)
        c.partition({0, 1, 2, 3}, {4})
        self.assertTrue(c.append(0, "a"))
        self.assertTrue(c.append(0, "b"))
        c.heal()
        self.assertFalse(c.elect(4), "node 4 missed committed entries and must not lead")


class Replication(unittest.TestCase):
    def test_write_commits_with_majority(self):
        c = Cluster(5)
        c.elect(0)
        c.partition({0, 1, 2}, {3, 4})
        self.assertTrue(c.append(0, "x"))
        self.assertEqual(c.nodes[0].commit, 1)

    def test_minority_leader_cannot_commit(self):
        c = Cluster(5)
        c.elect(0)
        c.partition({0, 1}, {2, 3, 4})
        self.assertFalse(c.append(0, "lost"))
        self.assertEqual(c.nodes[0].commit, 0)

    def test_new_leader_keeps_committed_entries_and_drops_uncommitted(self):
        c = Cluster(5)
        c.elect(0)
        self.assertTrue(c.append(0, "a"))
        c.partition({0, 1}, {2, 3, 4})
        self.assertFalse(c.append(0, "b"))
        self.assertTrue(c.elect(2))
        self.assertTrue(c.append(2, "c"))
        c.heal()
        self.assertFalse(c.append(0, "d"), "old leader must step down on seeing a higher term")
        c.replicate(2)
        expected = [(1, "a"), (2, "c")]
        for n in c.nodes:
            self.assertEqual(n.log, expected)
        self.assertEqual(c.nodes[2].commit, 2)


if __name__ == "__main__":
    unittest.main()
