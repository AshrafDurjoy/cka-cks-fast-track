"""Tests for checkpoint.py (manifest-last checkpoints). Written before checkpoint.py. Status: not run.

Run: python3 -m unittest discover -s ai-infra/training/tests -t ai-infra/training   (stdlib only, no torch)
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import checkpoint as ck  # noqa: E402


class Checkpoints(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_dir_has_no_checkpoint(self):
        self.assertIsNone(ck.latest_complete(self.d))

    def test_latest_complete_wins(self):
        ck.write(self.d, 10, {"rank0": b"a", "rank1": b"b"})
        ck.write(self.d, 20, {"rank0": b"c", "rank1": b"d"})
        self.assertEqual(ck.latest_complete(self.d), 20)
        self.assertEqual(ck.read(self.d, 20)["rank1"], b"d")

    def test_missing_manifest_means_incomplete(self):
        ck.write(self.d, 10, {"rank0": b"a"})
        ck.write_shard(self.d, 20, "rank0", b"partial")  # crashed before the manifest
        self.assertEqual(ck.latest_complete(self.d), 10)

    def test_corrupt_shard_is_skipped(self):
        ck.write(self.d, 10, {"rank0": b"a"})
        ck.write(self.d, 20, {"rank0": b"b"})
        with open(ck.shard_path(self.d, 20, "rank0"), "wb") as f:
            f.write(b"flipped")
        self.assertEqual(ck.latest_complete(self.d), 10)

    def test_prune_keeps_newest(self):
        for step in (10, 20, 30, 40):
            ck.write(self.d, step, {"rank0": b"x"})
        ck.prune(self.d, keep=2)
        self.assertEqual(ck.steps(self.d), [30, 40])


if __name__ == "__main__":
    unittest.main()
