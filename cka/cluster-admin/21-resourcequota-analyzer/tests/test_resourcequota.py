#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import resourcequota_analyzer as m

class TestResourceQuota(unittest.TestCase):
    def test_usage_percent(self):
        rq = {"status": {"hard": {"pods": "10"}, "used": {"pods": "5"}}}
        self.assertEqual(m.usage_percent(rq, "pods"), 50.0)
    def test_scopes(self):
        rq = {"spec": {"scopes": ["NotTerminating"]}}
        self.assertEqual(m.get_scopes(rq), ["NotTerminating"])

if __name__ == "__main__": unittest.main()
