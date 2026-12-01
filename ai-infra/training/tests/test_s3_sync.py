"""Tests for s3_sync.py with a fake S3 client (no boto3, no network). Status: not run.

Run: python3 ai-infra/training/tests/test_s3_sync.py
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import checkpoint as ck  # noqa: E402
import s3_sync  # noqa: E402


class FakeS3:
    def __init__(self):
        self.objects, self.order = {}, []

    def upload_file(self, path, bucket, key):
        with open(path, "rb") as f:
            self.objects[(bucket, key)] = f.read()
        self.order.append(key)

    def list_objects_v2(self, Bucket, Prefix=""):
        keys = [k for (b, k) in self.objects if b == Bucket and k.startswith(Prefix)]
        return {"Contents": [{"Key": k} for k in sorted(keys)]}


class Sync(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.s3 = FakeS3()

    def tearDown(self):
        self.tmp.cleanup()

    def test_manifest_uploaded_last(self):
        ck.write(self.d, 50, {"model": b"w"})
        s3_sync.sync(self.s3, self.d, "ckpts", "run-1")
        self.assertTrue(self.s3.order[-1].endswith("MANIFEST.json"))
        self.assertIn(("ckpts", "run-1/step-00000050/model.bin"), self.s3.objects)

    def test_incomplete_step_not_uploaded(self):
        ck.write(self.d, 50, {"model": b"w"})
        ck.write_shard(self.d, 100, "model", b"half")  # no manifest
        s3_sync.sync(self.s3, self.d, "ckpts", "run-1")
        self.assertFalse(any("step-00000100" in k for k in self.s3.order))

    def test_already_uploaded_step_skipped(self):
        ck.write(self.d, 50, {"model": b"w"})
        s3_sync.sync(self.s3, self.d, "ckpts", "run-1")
        n = len(self.s3.order)
        s3_sync.sync(self.s3, self.d, "ckpts", "run-1")
        self.assertEqual(len(self.s3.order), n)


if __name__ == "__main__":
    unittest.main()
