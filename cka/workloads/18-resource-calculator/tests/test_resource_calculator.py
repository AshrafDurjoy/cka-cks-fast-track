#!/usr/bin/env python3
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import resource_calculator as m

class TestResourceParsing(unittest.TestCase):
    def test_cpu_millicores(self): self.assertEqual(m.parse_cpu("500m"), 500)
    def test_cpu_cores(self): self.assertEqual(m.parse_cpu("2"), 2000)
    def test_memory_mi(self): self.assertEqual(m.parse_memory("512Mi"), 512 * 1024 * 1024)
    def test_memory_gi(self): self.assertEqual(m.parse_memory("1Gi"), 1024 * 1024 * 1024)

class TestResourceCalc(unittest.TestCase):
    def test_total_requests(self):
        pods = [{"spec": {"containers": [{"resources": {"requests": {"cpu": "100m", "memory": "128Mi"}}}]}}]
        total = m.calculate_total_requests(pods)
        self.assertEqual(total["cpu"], 100)

if __name__ == "__main__": unittest.main()
