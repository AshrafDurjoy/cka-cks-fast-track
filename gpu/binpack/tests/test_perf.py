"""Performance test for the simulator: 1,000 random jobs on 125 nodes in under 2 seconds,
and packing places more 8-GPU jobs than spreading over 20 seeds. Status: run here (threshold
is a starting guess, see docs/test-strategy.md).

Run: python3 gpu/binpack/tests/test_perf.py
"""

import os
import random
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sim  # noqa: E402

MAX_SECONDS = 2.0


class Performance(unittest.TestCase):
    def test_thousand_jobs_fast_enough(self):
        rng = random.Random(1)
        jobs = [rng.choice([1, 1, 1, 2, 2, 4, 8]) for _ in range(1000)]
        start = time.perf_counter()
        sim.run(nodes=125, gpus_per_node=8, jobs=jobs, policy="pack")
        sim.run(nodes=125, gpus_per_node=8, jobs=jobs, policy="spread")
        self.assertLess(time.perf_counter() - start, MAX_SECONDS)

    def test_pack_serves_big_jobs_not_job_count(self):
        # Found by running this test: under overload, spread places MORE jobs (small ones fill
        # every gap) while pack places more 8-GPU jobs. Job count is the wrong metric; the
        # whole-node jobs that fragmentation blocks are what packing protects.
        big_pack = big_spread = 0
        for seed in range(20):
            rng = random.Random(seed)
            jobs = [rng.choice([1, 2, 4, 8]) for _ in range(60)]
            for policy in ("pack", "spread"):
                r = sim.run(nodes=8, gpus_per_node=8, jobs=jobs, policy=policy)
                big = jobs.count(8) - r["waiting"].count(8)
                if policy == "pack":
                    big_pack += big
                else:
                    big_spread += big
        self.assertGreater(big_pack, big_spread)


if __name__ == "__main__":
    unittest.main()
