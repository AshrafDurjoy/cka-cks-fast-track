"""Tests for from_git.py and weekly.py. Written before them. Status: not run.

Run: python3 platform/metrics/tests/test_git_and_report.py   (needs git)
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import from_git  # noqa: E402
import weekly  # noqa: E402


def git(repo, *args, env=None):
    # the test repo must not depend on the user's signing setup (commit.gpgsign is often on)
    r = subprocess.run(["git", "-C", repo, "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise AssertionError(f"git {args}: {r.stderr.strip()}")


class FromGit(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", self.repo]))
        git(self.repo, "init", "-q")
        base = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.test",
                    GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.test")
        for i, ts in enumerate((1_000_000, 1_003_600, 1_090_000)):
            env = dict(base, GIT_AUTHOR_DATE=f"@{ts} +0000", GIT_COMMITTER_DATE=f"@{ts} +0000")
            with open(os.path.join(self.repo, f"f{i}"), "w") as f:
                f.write(str(i))
            git(self.repo, "add", ".", env=env)
            git(self.repo, "commit", "-q", "-m", f"c{i}", env=env)
            if i in (1, 2):
                git(self.repo, "tag", "-a", f"deploy-orders-{i}", "-m", "d", env=env)

    def test_commits_oldest_first(self):
        c = from_git.commits(self.repo)
        self.assertEqual([x["time"] for x in c], [1_000_000, 1_003_600, 1_090_000])

    def test_annotated_deploy_tags_point_at_commits(self):
        c = {x["sha"] for x in from_git.commits(self.repo)}
        d = from_git.deploys(self.repo)
        self.assertEqual(len(d), 2)
        self.assertTrue(all(x["sha"] in c for x in d))
        self.assertEqual(d[0]["service"], "orders")


class Report(unittest.TestCase):
    def test_markdown_has_every_measure(self):
        rep = {"deploys_per_week": 3.5, "lead_time_p50_h": 5.0, "change_failure_rate": 0.1, "restore_p50_h": 2.0, "band": "high"}
        md = weekly.markdown(rep, 0.66, 7)
        for want in ("Deploys per week | 3.5", "Lead time p50 | 5.0 h", "Change failure rate | 10%",
                     "Time to restore p50 | 2.0 h", "Golden-path adoption | 66%"):
            self.assertIn(want, md)

    def test_dashboard_is_valid_json_with_five_panels(self):
        d = json.loads(json.dumps(weekly.dashboard()))
        self.assertEqual(len(d["panels"]), 5)
        self.assertEqual(len({p["id"] for p in d["panels"]}), 5)
        self.assertTrue(all(p["targets"][0]["expr"].startswith("platform:") for p in d["panels"]))


if __name__ == "__main__":
    unittest.main()
