"""Tests for the memo and the usage-to-demand join. Written before both. Status: not run.

Run: python3 gpu/cost/tests/test_memo.py   (stdlib only)
"""

import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import commit as c  # noqa: E402
import usage_to_demand as u  # noqa: E402

P = {"committed": 1.5, "on_demand": 4.0, "spot": 1.2}


def sample(ts, gpus, sm):
    return {"labels": {"gpus": str(gpus)}, "ts": ts, "util": 0, "sm_active": sm}


class Usage(unittest.TestCase):
    def test_used_vs_allocated_per_hour(self):
        s = [sample(t * 300, 8, 0.5) for t in range(12)] + [sample(t * 300, 1, 0.0) for t in range(12)]
        self.assertEqual(u.hourly_used(s), [4])  # 8 GPUs at half activity for one hour
        self.assertEqual(u.hourly_allocated(s), [9])

    def test_b60_fake_export_joins(self):
        path = os.path.join(ROOT, "finops", "gpu-idle", "fake", "samples.json")
        with open(path) as f:
            used = u.hourly_used(json.load(f))
        self.assertEqual(len(used), 4)  # 0..180 minutes span hours 0 to 3
        self.assertLess(max(used), 11)


class Memo(unittest.TestCase):
    def test_memo_has_ask_evidence_and_regret_table(self):
        demand = [10] * 12 + [2] * 12
        text = c.memo(demand, P, 0.0, "Team research", "fake.json")
        self.assertIn("Commit to **10 GPUs**", text)
        self.assertIn("Break-even utilisation for a committed GPU: 38%", text)
        self.assertEqual(text.count("\n| "), 5)  # header, separator and 3 regret rows
        self.assertNotIn("{", text)

    def test_cli_writes_memo(self):
        out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "memo-test.md")
        subprocess.run([sys.executable, os.path.join(HERE, "commit.py"), os.path.join(HERE, "fake-demand.json"),
                        "--committed", "1.5", "--on-demand", "4.0", "--spot", "1.2", "--memo", out],
                       check=True, capture_output=True)
        with open(out) as f:
            self.assertIn("# GPU capacity request: GPU commitment", f.read())
        os.remove(out)


if __name__ == "__main__":
    unittest.main()
