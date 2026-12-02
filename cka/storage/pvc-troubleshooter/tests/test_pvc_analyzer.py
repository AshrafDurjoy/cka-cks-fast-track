#!/usr/bin/env python3
"""Unit tests for PVC troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import pvc_analyzer as m


class TestPVCStatus(unittest.TestCase):
    """Test PVC status parsing."""

    def test_pending_pvc(self):
        """Detect Pending PVC."""
        pvc = {
            "metadata": {"name": "data", "namespace": "default"},
            "status": {"phase": "Pending"}
        }
        self.assertEqual(m.get_pvc_status(pvc), "Pending")

    def test_bound_pvc(self):
        """Detect Bound PVC."""
        pvc = {
            "metadata": {"name": "data", "namespace": "default"},
            "status": {"phase": "Bound"}
        }
        self.assertEqual(m.get_pvc_status(pvc), "Bound")


class TestMatchingCheck(unittest.TestCase):
    """Test PVC-PV matching."""

    def test_capacity_match(self):
        """PV capacity matches PVC request."""
        pvc = {"spec": {"resources": {"requests": {"storage": "10Gi"}}}}
        pv = {"spec": {"capacity": {"storage": "10Gi"}}}
        self.assertTrue(m.capacity_matches(pvc, pv))

    def test_capacity_too_small(self):
        """PV capacity too small for PVC."""
        pvc = {"spec": {"resources": {"requests": {"storage": "10Gi"}}}}
        pv = {"spec": {"capacity": {"storage": "5Gi"}}}
        self.assertFalse(m.capacity_matches(pvc, pv))

    def test_access_mode_match(self):
        """Access modes match."""
        pvc = {"spec": {"accessModes": ["ReadWriteOnce"]}}
        pv = {"spec": {"accessModes": ["ReadWriteOnce"]}}
        self.assertTrue(m.access_modes_match(pvc, pv))

    def test_access_mode_mismatch(self):
        """Access modes don't match."""
        pvc = {"spec": {"accessModes": ["ReadWriteMany"]}}
        pv = {"spec": {"accessModes": ["ReadWriteOnce"]}}
        self.assertFalse(m.access_modes_match(pvc, pv))

    def test_storage_class_match(self):
        """Storage class matches."""
        pvc = {"spec": {"storageClassName": "fast"}}
        pv = {"spec": {"storageClassName": "fast"}}
        self.assertTrue(m.storage_class_matches(pvc, pv))

    def test_storage_class_mismatch(self):
        """Storage class doesn't match."""
        pvc = {"spec": {"storageClassName": "fast"}}
        pv = {"spec": {"storageClassName": "slow"}}
        self.assertFalse(m.storage_class_matches(pvc, pv))


class TestPVAvailability(unittest.TestCase):
    """Test PV availability checks."""

    def test_pv_available(self):
        """PV is Available."""
        pv = {"status": {"phase": "Available"}}
        self.assertTrue(m.pv_is_available(pv))

    def test_pv_bound(self):
        """Bound PV is not available."""
        pv = {"status": {"phase": "Bound"}}
        self.assertFalse(m.pv_is_available(pv))

    def test_pv_released(self):
        """Released PV is not available."""
        pv = {"status": {"phase": "Released"}}
        self.assertFalse(m.pv_is_available(pv))


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_no_pv(self):
        """Diagnose no matching PV."""
        pvc = {
            "metadata": {"name": "data", "namespace": "default"},
            "spec": {
                "storageClassName": "standard",
                "resources": {"requests": {"storage": "10Gi"}},
                "accessModes": ["ReadWriteOnce"]
            },
            "status": {"phase": "Pending"}
        }
        # Pass storage class so it's found, but no PVs
        diag = m.diagnose_pvc(pvc, [], [{"metadata": {"name": "standard"}}])
        self.assertEqual(diag["issue"], "no_matching_pv")

    def test_diagnose_no_storage_class(self):
        """Diagnose missing storage class."""
        pvc = {
            "metadata": {"name": "data", "namespace": "default"},
            "spec": {
                "storageClassName": "nonexistent",
                "resources": {"requests": {"storage": "10Gi"}},
                "accessModes": ["ReadWriteOnce"]
            },
            "status": {"phase": "Pending"}
        }
        diag = m.diagnose_pvc(pvc, [], [{"metadata": {"name": "standard"}}])
        self.assertEqual(diag["issue"], "storage_class_not_found")

    def test_diagnose_bound(self):
        """Bound PVC has no issue."""
        pvc = {
            "metadata": {"name": "data", "namespace": "default"},
            "spec": {},
            "status": {"phase": "Bound"}
        }
        diag = m.diagnose_pvc(pvc, [], [])
        self.assertEqual(diag["issue"], "none")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_no_matching_pv_rec(self):
        """Recommendations for no matching PV."""
        diag = {"issue": "no_matching_pv"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("pv" in r.lower() or "volume" in r.lower() for r in recs))

    def test_storage_class_rec(self):
        """Recommendations for missing storage class."""
        diag = {"issue": "storage_class_not_found", "storage_class": "fast"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("storageclass" in r.lower() or "class" in r.lower() for r in recs))


class TestParseSize(unittest.TestCase):
    """Test storage size parsing."""

    def test_parse_gi(self):
        """Parse Gi size."""
        self.assertEqual(m.parse_storage_size("10Gi"), 10 * 1024 * 1024 * 1024)

    def test_parse_mi(self):
        """Parse Mi size."""
        self.assertEqual(m.parse_storage_size("500Mi"), 500 * 1024 * 1024)

    def test_parse_ti(self):
        """Parse Ti size."""
        self.assertEqual(m.parse_storage_size("1Ti"), 1024 * 1024 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
