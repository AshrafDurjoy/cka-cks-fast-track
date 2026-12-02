"""Tests for memstat.py: read a cgroup v2 memory group (memory.current, memory.max, memory.high, memory.stat, memory.events)
and say in plain words what the numbers mean. Written before the code. Status: run on the work Mac with fixture files; never
run on a real container.

Not checked against kernel docs or cAdvisor source: working set = memory.current minus inactive_file (the common formula,
seen as a description in search snippets that say the working set includes active file cache and RSS mainly application
memory); the meaning of memory.events keys. Treat them as the course's working model.

Run: python3 linux/deep/07-memory-accounting/tests/test_memstat.py   (stdlib only)
"""

import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import memstat as ms  # noqa: E402

MIB = 1024 * 1024


def group(d, current, maximum="max", high="max", anon=0, file=0, inactive_file=0, events=None, extra=None):
    stat = {"anon": anon, "file": file, "inactive_file": inactive_file, "active_file": file - inactive_file, "shmem": 0,
            "kernel_stack": 0, "slab": 0, "sock": 0}
    stat.update(extra or {})
    ev = {"low": 0, "high": 0, "max": 0, "oom": 0, "oom_kill": 0}
    ev.update(events or {})
    files = {"memory.current": f"{current}\n", "memory.max": f"{maximum}\n", "memory.high": f"{high}\n",
             "memory.stat": "".join(f"{k} {v}\n" for k, v in stat.items()),
             "memory.events": "".join(f"{k} {v}\n" for k, v in ev.items())}
    for n, t in files.items():
        with open(os.path.join(d, n), "w") as f:
            f.write(t)
    return d


class TestRead(unittest.TestCase):
    def test_reads_numbers_and_unlimited(self):
        with tempfile.TemporaryDirectory() as d:
            s = ms.read(group(d, 300 * MIB, anon=100 * MIB, file=200 * MIB, inactive_file=150 * MIB))
        self.assertEqual(s["current"], 300 * MIB)
        self.assertIsNone(s["max"])
        self.assertIsNone(s["high"])
        self.assertEqual(s["stat"]["anon"], 100 * MIB)

    def test_reads_a_limit(self):
        with tempfile.TemporaryDirectory() as d:
            s = ms.read(group(d, 10, maximum=512 * MIB, high=400 * MIB))
        self.assertEqual((s["max"], s["high"]), (512 * MIB, 400 * MIB))

    def test_missing_file_names_which_one(self):
        with tempfile.TemporaryDirectory() as d:
            group(d, 10)
            os.remove(os.path.join(d, "memory.stat"))
            with self.assertRaises(ValueError) as cm:
                ms.read(d)
        self.assertIn("memory.stat", str(cm.exception))

    def test_garbage_number_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            group(d, 10)
            with open(os.path.join(d, "memory.current"), "w") as f:
                f.write("lots\n")
            with self.assertRaises(ValueError):
                ms.read(d)


class TestNumbers(unittest.TestCase):
    def snap(self, **kw):
        with tempfile.TemporaryDirectory() as d:
            return ms.read(group(d, **kw))

    def test_working_set_is_current_minus_inactive_file(self):
        s = self.snap(current=400 * MIB, anon=100 * MIB, file=300 * MIB, inactive_file=250 * MIB)
        self.assertEqual(ms.working_set(s), 150 * MIB)

    def test_working_set_never_negative(self):
        s = self.snap(current=10 * MIB, anon=1, file=1, inactive_file=50 * MIB)
        self.assertEqual(ms.working_set(s), 0)

    def test_headroom(self):
        s = self.snap(current=400 * MIB, maximum=512 * MIB, anon=300 * MIB, file=100 * MIB, inactive_file=50 * MIB)
        self.assertEqual(ms.headroom(s), 512 * MIB - 350 * MIB)
        self.assertIsNone(ms.headroom(self.snap(current=1)))


class TestExplain(unittest.TestCase):
    def explain(self, **kw):
        with tempfile.TemporaryDirectory() as d:
            return ms.explain(ms.read(group(d, **kw)))

    def test_cache_heavy_group_is_not_a_leak(self):
        t = self.explain(current=480 * MIB, maximum=512 * MIB, anon=60 * MIB, file=420 * MIB, inactive_file=400 * MIB)
        self.assertIn("page cache", t)
        self.assertIn("not a leak", t)
        self.assertNotIn("close to the limit", t)

    def test_working_set_near_limit_warns(self):
        t = self.explain(current=500 * MIB, maximum=512 * MIB, anon=480 * MIB, file=20 * MIB, inactive_file=5 * MIB)
        self.assertIn("close to the limit", t)

    def test_oom_kills_are_reported(self):
        t = self.explain(current=100 * MIB, maximum=512 * MIB, anon=100 * MIB, events={"oom": 2, "oom_kill": 2})
        self.assertIn("2 OOM kill", t)

    def test_memory_high_crossed_is_reported_as_slowdown(self):
        t = self.explain(current=450 * MIB, maximum=512 * MIB, high=400 * MIB, anon=450 * MIB, events={"high": 37})
        self.assertIn("memory.high", t)
        self.assertIn("slowed", t)

    def test_unlimited_group_says_so(self):
        t = self.explain(current=100 * MIB, anon=100 * MIB)
        self.assertIn("no memory limit", t)

    def test_no_em_dash(self):
        self.assertNotIn("\u2014", self.explain(current=100 * MIB, maximum=512 * MIB, anon=100 * MIB))


class TestTrend(unittest.TestCase):
    def snaps(self, a1, a2, maximum=512 * MIB):
        out = []
        for anon in (a1, a2):
            with tempfile.TemporaryDirectory() as d:
                out.append(ms.read(group(d, current=anon + 10 * MIB, maximum=maximum, anon=anon, file=10 * MIB, inactive_file=10 * MIB)))
        return out

    def test_growth_and_time_to_limit(self):
        a, b = self.snaps(100 * MIB, 160 * MIB)             # +60 MiB in 60 s
        t = ms.trend(a, b, 60)
        self.assertAlmostEqual(t["anon_mib_per_min"], 60, places=3)
        # working set now 160 MiB, limit 512 MiB, so 352 MiB left at 60 MiB/min
        self.assertAlmostEqual(t["minutes_to_limit"], 352 / 60, places=2)

    def test_flat_memory_has_no_eta(self):
        a, b = self.snaps(100 * MIB, 100 * MIB)
        self.assertIsNone(ms.trend(a, b, 60)["minutes_to_limit"])

    def test_no_limit_has_no_eta(self):
        a, b = self.snaps(100 * MIB, 160 * MIB, maximum="max")
        self.assertIsNone(ms.trend(a, b, 60)["minutes_to_limit"])

    def test_bad_interval(self):
        a, b = self.snaps(1, 2)
        with self.assertRaises(ValueError):
            ms.trend(a, b, 0)


class TestPerf(unittest.TestCase):
    def test_2000_groups_under_a_second(self):
        with tempfile.TemporaryDirectory() as d:
            ms.read(group(d, 400 * MIB, 512 * MIB, anon=100 * MIB, file=300 * MIB, inactive_file=250 * MIB))
            t = time.time()
            for _ in range(2000):
                ms.explain(ms.read(d))
            self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
