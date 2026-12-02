#!/usr/bin/env python3
"""Unit tests for ETCD health checker."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import etcd_health as m


class TestEndpointHealth(unittest.TestCase):
    """Test endpoint health parsing."""

    def test_parse_healthy(self):
        """Parse healthy endpoint status."""
        output = '{"health":"true","reason":""}'
        result = m.parse_health_output(output)
        self.assertTrue(result["healthy"])

    def test_parse_unhealthy(self):
        """Parse unhealthy endpoint status."""
        output = '{"health":"false","reason":"connection refused"}'
        result = m.parse_health_output(output)
        self.assertFalse(result["healthy"])
        self.assertIn("connection", result["reason"])

    def test_parse_invalid(self):
        """Handle invalid output."""
        output = "not json"
        result = m.parse_health_output(output)
        self.assertFalse(result["healthy"])


class TestMemberStatus(unittest.TestCase):
    """Test member status parsing."""

    def test_parse_member_list(self):
        """Parse member list output."""
        output = """+------------------+---------+-------+---------------------------+---------------------------+
|        ID        | STATUS  | NAME  |        PEER ADDRS         |       CLIENT ADDRS        |
+------------------+---------+-------+---------------------------+---------------------------+
| 8e9e05c52164694d | started | etcd0 | https://10.0.1.10:2380    | https://10.0.1.10:2379    |
| bd388e7810915853 | started | etcd1 | https://10.0.1.11:2380    | https://10.0.1.11:2379    |
| c7f5e3c5e3c5e3c5 | started | etcd2 | https://10.0.1.12:2380    | https://10.0.1.12:2379    |
+------------------+---------+-------+---------------------------+---------------------------+"""
        members = m.parse_member_list(output)
        self.assertEqual(len(members), 3)
        self.assertEqual(members[0]["name"], "etcd0")
        self.assertEqual(members[0]["status"], "started")

    def test_parse_empty_list(self):
        """Handle empty member list."""
        output = ""
        members = m.parse_member_list(output)
        self.assertEqual(len(members), 0)


class TestQuorumCheck(unittest.TestCase):
    """Test quorum calculations."""

    def test_quorum_3_members(self):
        """3-member cluster needs 2 for quorum."""
        self.assertEqual(m.quorum_needed(3), 2)

    def test_quorum_5_members(self):
        """5-member cluster needs 3 for quorum."""
        self.assertEqual(m.quorum_needed(5), 3)

    def test_quorum_1_member(self):
        """1-member cluster needs 1 for quorum."""
        self.assertEqual(m.quorum_needed(1), 1)

    def test_has_quorum(self):
        """Check quorum status."""
        self.assertTrue(m.has_quorum(3, 2))  # 2 of 3
        self.assertTrue(m.has_quorum(3, 3))  # 3 of 3
        self.assertFalse(m.has_quorum(3, 1))  # 1 of 3
        self.assertFalse(m.has_quorum(5, 2))  # 2 of 5


class TestAlarmCheck(unittest.TestCase):
    """Test alarm parsing."""

    def test_no_alarms(self):
        """No alarms returns empty."""
        output = "memberID:8e9e05c52164694d alarm:NONE"
        alarms = m.parse_alarms(output)
        self.assertEqual(len(alarms), 0)

    def test_space_alarm(self):
        """Detect NOSPACE alarm."""
        output = "memberID:8e9e05c52164694d alarm:NOSPACE"
        alarms = m.parse_alarms(output)
        self.assertIn("NOSPACE", alarms)

    def test_corrupt_alarm(self):
        """Detect CORRUPT alarm."""
        output = "memberID:8e9e05c52164694d alarm:CORRUPT"
        alarms = m.parse_alarms(output)
        self.assertIn("CORRUPT", alarms)


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_healthy(self):
        """Healthy cluster diagnosis."""
        status = {
            "members": [
                {"name": "etcd0", "status": "started", "healthy": True},
                {"name": "etcd1", "status": "started", "healthy": True},
                {"name": "etcd2", "status": "started", "healthy": True},
            ],
            "alarms": [],
            "leader": "etcd0",
        }
        diag = m.diagnose_cluster(status)
        self.assertEqual(diag["issue"], "none")

    def test_diagnose_no_leader(self):
        """No leader diagnosis."""
        status = {
            "members": [
                {"name": "etcd0", "status": "started", "healthy": True},
                {"name": "etcd1", "status": "started", "healthy": True},
            ],
            "alarms": [],
            "leader": None,
        }
        diag = m.diagnose_cluster(status)
        self.assertEqual(diag["issue"], "no_leader")

    def test_diagnose_lost_quorum(self):
        """Lost quorum diagnosis."""
        status = {
            "members": [
                {"name": "etcd0", "status": "started", "healthy": True},
                {"name": "etcd1", "status": "started", "healthy": False},
                {"name": "etcd2", "status": "started", "healthy": False},
            ],
            "alarms": [],
            "leader": None,
        }
        diag = m.diagnose_cluster(status)
        self.assertEqual(diag["issue"], "lost_quorum")

    def test_diagnose_alarm(self):
        """Alarm diagnosis."""
        status = {
            "members": [
                {"name": "etcd0", "status": "started", "healthy": True},
            ],
            "alarms": ["NOSPACE"],
            "leader": "etcd0",
        }
        diag = m.diagnose_cluster(status)
        self.assertEqual(diag["issue"], "alarm_active")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_no_leader_recs(self):
        """No leader recommendations."""
        diag = {"issue": "no_leader"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("leader" in r.lower() for r in recs))

    def test_lost_quorum_recs(self):
        """Lost quorum recommendations."""
        diag = {"issue": "lost_quorum"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("quorum" in r.lower() or "restore" in r.lower() for r in recs))

    def test_nospace_recs(self):
        """NOSPACE alarm recommendations."""
        diag = {"issue": "alarm_active", "alarms": ["NOSPACE"]}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("compact" in r.lower() or "defrag" in r.lower() for r in recs))


class TestBackupValidation(unittest.TestCase):
    """Test backup validation."""

    def test_validate_snapshot_path(self):
        """Validate snapshot file path."""
        # Just test the validation function exists
        self.assertTrue(callable(m.validate_snapshot_path))

    def test_backup_command(self):
        """Generate backup command."""
        cmd = m.get_backup_command("/backup/etcd-snapshot.db", "https://127.0.0.1:2379")
        self.assertIn("snapshot", cmd)
        self.assertIn("etcd-snapshot.db", cmd)


if __name__ == "__main__":
    unittest.main()
