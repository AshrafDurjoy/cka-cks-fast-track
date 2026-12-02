#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import volumesnapshot_analyzer as m

class TestVolumeSnapshot(unittest.TestCase):
    def test_ready_to_use(self):
        vs = {"status": {"readyToUse": True}}
        self.assertTrue(m.is_ready(vs))
    def test_not_ready(self):
        vs = {"status": {"readyToUse": False}}
        self.assertFalse(m.is_ready(vs))
    def test_source_pvc(self):
        vs = {"spec": {"source": {"persistentVolumeClaimName": "my-pvc"}}}
        self.assertEqual(m.get_source_pvc(vs), "my-pvc")

if __name__ == "__main__": unittest.main()
