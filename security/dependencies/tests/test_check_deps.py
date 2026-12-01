"""Tests for check_deps.py on fixture repos built in temp folders. Written before the checker.
Status: not run.

Run: python3 security/dependencies/tests/test_check_deps.py   (stdlib only)
"""

import os
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import check_deps as c  # noqa: E402

H = "--hash=sha256:" + "0" * 64


def repo(files):
    d = tempfile.mkdtemp()
    for rel, body in files.items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(body)
    return d


GOOD = {
    "requirements.txt": f"requests==2.32.3 \\\n    {H}\n# comment\nurllib3==2.2.3 {H}\n",
    "package.json": "{}", "package-lock.json": "{}",
    ".npmrc": "ignore-scripts=true\nmin-release-age=7\n",
    "pyproject.toml": "[tool.uv]\nexclude-newer = \"2026-11-24T00:00:00Z\"\n",
    ".github/workflows/deploy.yml": "permissions:\n  id-token: write\njobs:\n  d:\n    steps:\n      - run: kubectl apply -f x\n",
}


class Check(unittest.TestCase):
    def mk(self, files):
        d = repo(files)
        self.addCleanup(shutil.rmtree, d)
        return d

    def test_good_repo_passes(self):
        self.assertEqual(c.check(self.mk(GOOD)), [])

    def test_unhashed_requirement(self):
        f = dict(GOOD, **{"requirements.txt": "requests==2.32.3\n"})
        self.assertEqual(c.check(self.mk(f)), ["requirements.txt: 'requests==2.32.3' has no --hash"])

    def test_npm_without_lock_scripts_or_age(self):
        f = dict(GOOD)
        f.pop("package-lock.json")
        f[".npmrc"] = "min-release-age=1\n"
        found = c.check(self.mk(f))
        self.assertIn("package.json without a lockfile", found)
        self.assertIn(".npmrc: set ignore-scripts=true", found)
        self.assertTrue(any("min-release-age" in x for x in found))

    def test_uv_without_age_gate(self):
        f = dict(GOOD, **{"pyproject.toml": "[tool.uv]\n"})
        self.assertTrue(any("exclude-newer" in x for x in c.check(self.mk(f))))

    def test_long_lived_kubeconfig_and_no_oidc(self):
        wf = "jobs:\n  d:\n    steps:\n      - run: echo ${{ secrets.PROD_KUBECONFIG }} > k; kubectl --kubeconfig k get pods\n"
        found = c.check(self.mk(dict(GOOD, **{".github/workflows/deploy.yml": wf})))
        self.assertTrue(any("long-lived credential secrets.PROD_KUBECONFIG" in x for x in found))
        self.assertTrue(any("id-token: write" in x for x in found))

    def test_kind_only_ci_needs_no_oidc(self):
        wf = "jobs:\n  t:\n    steps:\n      - run: kind create cluster && kubectl get nodes\n"
        self.assertEqual(c.check(self.mk(dict(GOOD, **{".github/workflows/deploy.yml": wf}))), [])

    def test_repo_without_these_files_passes(self):
        self.assertEqual(c.check(self.mk({"README.md": "x"})), [])


class Performance(unittest.TestCase):
    def test_2000_requirement_lines_under_one_second(self):
        body = "".join(f"pkg{i}==1.0.{i} {H}\n" for i in range(2000))
        d = repo({"requirements.txt": body})
        self.addCleanup(shutil.rmtree, d)
        t = time.perf_counter()
        self.assertEqual(c.check(d), [])
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
