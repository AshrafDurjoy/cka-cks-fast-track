#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import limitrange_analyzer as m

class TestLimitRange(unittest.TestCase):
    def test_has_default(self):
        lr = {"spec": {"limits": [{"default": {"cpu": "500m"}}]}}
        self.assertTrue(m.has_defaults(lr))
    def test_no_default(self):
        lr = {"spec": {"limits": [{"max": {"cpu": "1"}}]}}
        self.assertFalse(m.has_defaults(lr))
    def test_type_container(self):
        lr = {"spec": {"limits": [{"type": "Container"}]}}
        self.assertEqual(m.get_limit_types(lr), ["Container"])

if __name__ == "__main__": unittest.main()
