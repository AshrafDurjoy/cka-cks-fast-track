"""Tests for the course browser index. Written before build_index.py. Status: not run.

Run: python3 tools/site/tests/test_build_index.py   (stdlib only)
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import build_index as bi  # noqa: E402


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


class BuildIndex(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = self.tmp.name
        write(self.r, "README.md", "# Course\n\nStart here.\n")
        write(self.r, "cka/workloads/01-rollout/README.md", "# Rollout and rollback\n\nStatus: not run\n\nBody.\n")
        write(self.r, "cka/workloads/01-rollout/verify.sh", "#!/bin/bash\n")
        write(self.r, "docs/research/ads.md", "# Ads\n")
        write(self.r, ".git/HEAD.md", "# not me\n")
        write(self.r, "node_modules/x/README.md", "# not me either\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_finds_markdown_and_skips_hidden_and_vendor(self):
        paths = [e["path"] for e in bi.build(self.r)["docs"]]
        self.assertIn("README.md", paths)
        self.assertIn("cka/workloads/01-rollout/README.md", paths)
        self.assertNotIn(".git/HEAD.md", paths)
        self.assertFalse(any(p.startswith("node_modules") for p in paths))

    def test_title_section_and_status(self):
        e = {d["path"]: d for d in bi.build(self.r)["docs"]}["cka/workloads/01-rollout/README.md"]
        self.assertEqual(e["title"], "Rollout and rollback")
        self.assertEqual(e["section"], "cka")
        self.assertEqual(e["status"], "not run")

    def test_lesson_scripts_listed(self):
        e = {d["path"]: d for d in bi.build(self.r)["docs"]}["cka/workloads/01-rollout/README.md"]
        self.assertEqual(e["scripts"], ["verify.sh"])

    def test_text_kept_for_search_and_capped(self):
        write(self.r, "big.md", "# Big\n" + "x" * 50000)
        e = {d["path"]: d for d in bi.build(self.r)["docs"]}["big.md"]
        self.assertLessEqual(len(e["text"]), bi.TEXT_CAP)

    def test_written_file_is_valid_json(self):
        out = os.path.join(self.r, "site", "manifest.json")
        bi.write_manifest(self.r, out)
        with open(out) as f:
            data = json.load(f)
        self.assertGreaterEqual(len(data["docs"]), 3)
        self.assertEqual(data["docs"][0]["path"], "README.md")  # root README first


if __name__ == "__main__":
    unittest.main()
