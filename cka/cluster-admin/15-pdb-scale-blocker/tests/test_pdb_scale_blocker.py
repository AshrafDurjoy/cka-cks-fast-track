#!/usr/bin/env python3
"""
Unit tests for pdb_scale_blocker.py

Tests first, following project conventions.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
import pdb_scale_blocker as m


class TestParsePDBStatus(unittest.TestCase):
    """Tests for parse_pdb_status function."""

    def test_healthy_pdb(self):
        """PDB with available disruptions is not blocking."""
        pdb = {
            "metadata": {"name": "my-app", "namespace": "default"},
            "spec": {"minAvailable": 1, "selector": {"matchLabels": {"app": "web"}}},
            "status": {
                "currentHealthy": 3,
                "desiredHealthy": 1,
                "disruptionsAllowed": 2,
                "expectedPods": 3,
            },
        }
        result = m.parse_pdb_status(pdb)
        self.assertFalse(result["blocking"])
        self.assertEqual(result["allowed"], 2)

    def test_blocking_pdb_zero_allowed(self):
        """PDB with zero disruptions allowed is blocking."""
        pdb = {
            "metadata": {"name": "critical", "namespace": "prod"},
            "spec": {"minAvailable": 2, "selector": {"matchLabels": {"app": "db"}}},
            "status": {
                "currentHealthy": 2,
                "desiredHealthy": 2,
                "disruptionsAllowed": 0,
                "expectedPods": 2,
            },
        }
        result = m.parse_pdb_status(pdb)
        self.assertTrue(result["blocking"])
        self.assertEqual(result["allowed"], 0)
        self.assertIn("reason", result)

    def test_unhealthy_pdb(self):
        """PDB with fewer healthy pods than desired is blocking."""
        pdb = {
            "metadata": {"name": "degraded", "namespace": "default"},
            "spec": {"maxUnavailable": 1, "selector": {"matchLabels": {"app": "api"}}},
            "status": {
                "currentHealthy": 1,
                "desiredHealthy": 2,
                "disruptionsAllowed": 0,
                "expectedPods": 3,
            },
        }
        result = m.parse_pdb_status(pdb)
        self.assertTrue(result["blocking"])
        self.assertIn("unhealthy", result["reason"].lower())


class TestIdentifyBlockingPDBs(unittest.TestCase):
    """Tests for identify_blocking_pdbs function."""

    def test_no_pdbs(self):
        """Empty PDB list returns empty blockers."""
        blockers = m.identify_blocking_pdbs([])
        self.assertEqual(blockers, [])

    def test_mixed_pdbs(self):
        """Only blocking PDBs are returned."""
        pdbs = [
            {
                "metadata": {"name": "healthy", "namespace": "ns1"},
                "spec": {"minAvailable": 1, "selector": {"matchLabels": {}}},
                "status": {"disruptionsAllowed": 2, "currentHealthy": 3, "desiredHealthy": 1, "expectedPods": 3},
            },
            {
                "metadata": {"name": "blocker", "namespace": "ns2"},
                "spec": {"minAvailable": 2, "selector": {"matchLabels": {}}},
                "status": {"disruptionsAllowed": 0, "currentHealthy": 2, "desiredHealthy": 2, "expectedPods": 2},
            },
        ]
        blockers = m.identify_blocking_pdbs(pdbs)
        self.assertEqual(len(blockers), 1)
        self.assertEqual(blockers[0]["name"], "blocker")


class TestCalculateSlack(unittest.TestCase):
    """Tests for calculate_slack function."""

    def test_minAvailable_slack(self):
        """minAvailable PDB calculates slack correctly."""
        pdb = {
            "spec": {"minAvailable": 2},
            "status": {"currentHealthy": 5, "expectedPods": 5},
        }
        slack = m.calculate_slack(pdb)
        self.assertEqual(slack, 3)  # 5 - 2 = 3

    def test_maxUnavailable_slack(self):
        """maxUnavailable PDB calculates slack correctly."""
        pdb = {
            "spec": {"maxUnavailable": 1},
            "status": {"currentHealthy": 3, "expectedPods": 3},
        }
        slack = m.calculate_slack(pdb)
        self.assertEqual(slack, 1)  # min(1, 3) = 1

    def test_percentage_minAvailable(self):
        """Percentage minAvailable parses correctly."""
        pdb = {
            "spec": {"minAvailable": "50%"},
            "status": {"currentHealthy": 4, "expectedPods": 4},
        }
        slack = m.calculate_slack(pdb)
        self.assertEqual(slack, 2)  # 4 - ceil(4 * 0.5) = 4 - 2 = 2


class TestRecommendations(unittest.TestCase):
    """Tests for recommend_fix function."""

    def test_recommend_scale_up(self):
        """Recommend scale up when replicas are too low."""
        pdb = {
            "metadata": {"name": "tight", "namespace": "default"},
            "spec": {"minAvailable": 2, "selector": {"matchLabels": {"app": "web"}}},
            "status": {"currentHealthy": 2, "desiredHealthy": 2, "expectedPods": 2, "disruptionsAllowed": 0},
        }
        rec = m.recommend_fix(pdb)
        self.assertIn("scale", rec.lower())

    def test_recommend_increase_maxUnavailable(self):
        """Recommend increasing maxUnavailable when at minimum."""
        pdb = {
            "metadata": {"name": "strict", "namespace": "default"},
            "spec": {"maxUnavailable": 0, "selector": {"matchLabels": {"app": "api"}}},
            "status": {"currentHealthy": 3, "desiredHealthy": 3, "expectedPods": 3, "disruptionsAllowed": 0},
        }
        rec = m.recommend_fix(pdb)
        self.assertIn("maxUnavailable", rec)


class TestPDBCheck(unittest.TestCase):
    """Tests for the main check_pdbs function."""

    def test_check_pdbs_returns_summary(self):
        """check_pdbs returns a summary with counts."""
        pdbs = [
            {
                "metadata": {"name": "pdb1", "namespace": "ns1"},
                "spec": {"minAvailable": 1, "selector": {"matchLabels": {}}},
                "status": {"disruptionsAllowed": 2, "currentHealthy": 3, "desiredHealthy": 1, "expectedPods": 3},
            },
            {
                "metadata": {"name": "pdb2", "namespace": "ns2"},
                "spec": {"minAvailable": 2, "selector": {"matchLabels": {}}},
                "status": {"disruptionsAllowed": 0, "currentHealthy": 2, "desiredHealthy": 2, "expectedPods": 2},
            },
        ]
        summary = m.check_pdbs(pdbs)
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["blocking_count"], 1)
        self.assertEqual(len(summary["blockers"]), 1)


class TestNodeBlockers(unittest.TestCase):
    """Tests for find_node_blockers function."""

    def test_node_blocker_detection(self):
        """Finds which PDB blocks a specific node."""
        pods = [
            {"metadata": {"name": "pod1", "namespace": "default", "labels": {"app": "web"}}, "spec": {"nodeName": "node1"}},
            {"metadata": {"name": "pod2", "namespace": "default", "labels": {"app": "db"}}, "spec": {"nodeName": "node1"}},
        ]
        pdbs = [
            {
                "metadata": {"name": "web-pdb", "namespace": "default"},
                "spec": {"minAvailable": 1, "selector": {"matchLabels": {"app": "web"}}},
                "status": {"disruptionsAllowed": 1, "currentHealthy": 2, "desiredHealthy": 1, "expectedPods": 2},
            },
            {
                "metadata": {"name": "db-pdb", "namespace": "default"},
                "spec": {"minAvailable": 1, "selector": {"matchLabels": {"app": "db"}}},
                "status": {"disruptionsAllowed": 0, "currentHealthy": 1, "desiredHealthy": 1, "expectedPods": 1},
            },
        ]
        blockers = m.find_node_blockers("node1", pods, pdbs)
        self.assertEqual(len(blockers), 1)
        self.assertEqual(blockers[0]["pdb_name"], "db-pdb")


class TestMatchLabels(unittest.TestCase):
    """Tests for label matching logic."""

    def test_simple_match(self):
        """Simple label match works."""
        selector = {"matchLabels": {"app": "web"}}
        labels = {"app": "web", "env": "prod"}
        self.assertTrue(m.selector_matches(selector, labels))

    def test_no_match(self):
        """Non-matching labels return False."""
        selector = {"matchLabels": {"app": "web"}}
        labels = {"app": "api"}
        self.assertFalse(m.selector_matches(selector, labels))

    def test_empty_selector(self):
        """Empty selector matches everything."""
        selector = {"matchLabels": {}}
        labels = {"app": "web"}
        self.assertTrue(m.selector_matches(selector, labels))

    def test_missing_labels(self):
        """Missing labels returns False."""
        selector = {"matchLabels": {"app": "web", "version": "v1"}}
        labels = {"app": "web"}
        self.assertFalse(m.selector_matches(selector, labels))


class TestPercentageParsing(unittest.TestCase):
    """Tests for parse_int_or_percent function."""

    def test_int_value(self):
        """Integer value parsed correctly."""
        self.assertEqual(m.parse_int_or_percent(3, 10), 3)

    def test_percent_value(self):
        """Percentage value parsed correctly."""
        self.assertEqual(m.parse_int_or_percent("50%", 10), 5)

    def test_percent_rounds_up(self):
        """Percentage rounds up for minAvailable."""
        # 33% of 10 = 3.3 -> ceil = 4 for minAvailable
        self.assertEqual(m.parse_int_or_percent("33%", 10, round_up=True), 4)

    def test_percent_rounds_down(self):
        """Percentage rounds down for maxUnavailable."""
        # 33% of 10 = 3.3 -> floor = 3 for maxUnavailable
        self.assertEqual(m.parse_int_or_percent("33%", 10, round_up=False), 3)


if __name__ == "__main__":
    unittest.main()
