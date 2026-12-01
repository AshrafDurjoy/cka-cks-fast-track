"""Tests for the fake DCGM exporter. Written before exporter.py. Status: not run.

Run: python3 -m unittest gpu/fake/tests/test_exporter.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import exporter  # noqa: E402


class Render(unittest.TestCase):
    def test_one_line_per_gpu_with_namespace(self):
        text = exporter.render([("team-a", 0, 80), ("team-b", 1, 2)])
        self.assertIn('DCGM_FI_DEV_GPU_UTIL{gpu="0",namespace="team-a"} 80', text)
        self.assertIn('DCGM_FI_DEV_GPU_UTIL{gpu="1",namespace="team-b"} 2', text)
        self.assertTrue(text.startswith("# HELP DCGM_FI_DEV_GPU_UTIL"))

    def test_parse_spec(self):
        self.assertEqual(exporter.parse("team-a:80,team-b:2"), [("team-a", 0, 80), ("team-b", 1, 2)])

    def test_bad_spec_rejected(self):
        with self.assertRaises(ValueError):
            exporter.parse("team-a:150")


if __name__ == "__main__":
    unittest.main()
