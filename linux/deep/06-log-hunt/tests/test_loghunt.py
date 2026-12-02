"""Tests for the log-hunt generator and grader. Written before gen.py and grade.py. Status: not run.

Run: python3 linux/deep/06-log-hunt/tests/test_loghunt.py   (stdlib only)
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import gen  # noqa: E402
import grade  # noqa: E402

FILES = ("app.log", "access.log", "kern.log", "journal.txt")


def read_all(d):
    out = []
    for f in FILES:
        with open(os.path.join(d, f)) as fh:
            out.append(fh.read())
    return "".join(out)


class Generator(unittest.TestCase):
    def make(self, seed, cause=None, lines=4000):
        d = tempfile.mkdtemp()
        self.addCleanup(lambda: subprocess.run(["rm", "-r", d]))
        ans = gen.generate(d, seed=seed, cause=cause, lines=lines)
        return d, ans

    def test_writes_four_logs_and_hidden_answer(self):
        d, ans = self.make(1)
        for f in FILES:
            self.assertTrue(os.path.getsize(os.path.join(d, f)) > 0, f)
        with open(os.path.join(d, ".answer", "answer.json")) as fh:
            self.assertEqual(json.load(fh), ans)
        self.assertIn(ans["cause"], gen.CAUSES)

    def test_same_seed_same_scenario(self):
        d1, a1 = self.make(7)
        d2, a2 = self.make(7)
        self.assertEqual(a1, a2)
        with open(os.path.join(d1, "app.log")) as x, open(os.path.join(d2, "app.log")) as y:
            self.assertEqual(x.read(), y.read())

    def test_every_cause_leaves_its_signature_after_first_seen(self):
        for cause, sig in gen.SIGNATURES.items():
            d, ans = self.make(3, cause=cause)
            text = read_all(d)
            self.assertIn(sig, text, cause)
            self.assertGreaterEqual(text.count(sig), 5, cause)

    def test_5xx_rise_after_the_cause(self):
        d, ans = self.make(5)
        before = after = 0
        with open(os.path.join(d, "access.log")) as fh:
            for line in fh:
                ts = line.split('"')[0].split("[")[1].split("]")[0]
                code = int(line.split('" ')[1].split()[0])
                if code >= 500:
                    if ts < ans["first_seen"]:
                        before += 1
                    else:
                        after += 1
        self.assertGreater(after, 5 * max(1, before))

    def test_a_decoy_appears_but_only_once(self):
        d, ans = self.make(9)
        text = read_all(d)
        decoys = [c for c, sig in gen.SIGNATURES.items() if c != ans["cause"] and sig in text]
        self.assertEqual(len(decoys), 1)
        self.assertEqual(text.count(gen.SIGNATURES[decoys[0]]), 1)


class Grader(unittest.TestCase):
    ANS = {"cause": "oom_kill", "first_seen": "2026-12-01T10:23:45Z"}

    def test_right_cause_within_a_minute(self):
        self.assertTrue(grade.grade({"cause": "oom_kill", "first_seen": "2026-12-01T10:24:30Z"}, self.ANS)["pass"])

    def test_right_cause_wrong_time(self):
        r = grade.grade({"cause": "oom_kill", "first_seen": "2026-12-01T10:30:00Z"}, self.ANS)
        self.assertFalse(r["pass"])
        self.assertIn("time", r["why"])

    def test_wrong_cause(self):
        self.assertFalse(grade.grade({"cause": "disk_full", "first_seen": "2026-12-01T10:23:45Z"}, self.ANS)["pass"])


class Performance(unittest.TestCase):
    def test_200k_lines_under_two_seconds(self):
        d = tempfile.mkdtemp()
        t = time.perf_counter()
        gen.generate(d, seed=11, lines=200_000)
        elapsed = time.perf_counter() - t
        subprocess.run(["rm", "-r", d])
        self.assertLess(elapsed, 2.0)


if __name__ == "__main__":
    unittest.main()
