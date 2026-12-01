"""Check that the command line flags this repo's scripts and READMEs rely on exist in the tools installed on this machine. Written as a table first.
Status: run on the work Mac, where kubectl v1.33.x, terraform, helm, kind, docker, shellcheck and etcdctl are installed. A tool that is not installed
is skipped and the skip says so, so the same test is worth rerunning on the personal MacBook with newer versions.

What it proves: the flag EXISTS in that tool's own help text. It does not prove the flag does what a README says, and it only covers the tool versions
installed here (kubectl 1.33 is older than the Kubernetes 1.37 the course discusses). The help text of an installed tool is the cheapest authoritative
source there is, which is why the table exists.

Run: python3 -m unittest discover -s tools/tests -t .
"""

import re
import shutil
import subprocess
import unittest

# (label, command that prints help, flags that must appear in it)
TABLE = [
    ("kubectl drain", ["kubectl", "drain", "--help"], ["--ignore-daemonsets", "--delete-emptydir-data", "--timeout", "--dry-run"]),
    ("kubectl uncordon", ["kubectl", "uncordon", "--help"], []),
    ("kubectl apply", ["kubectl", "apply", "--help"], ["--dry-run", "--server-side", "--recursive", "--filename"]),
    ("kubectl get", ["kubectl", "get", "--help"], ["--raw", "--output", "--sort-by", "--show-labels", "--all-namespaces", "--field-selector"]),
    ("kubectl logs", ["kubectl", "logs", "--help"], ["--previous", "--all-containers", "--tail"]),
    ("kubectl exec", ["kubectl", "exec", "--help"], ["--container", "--stdin", "--tty"]),
    ("kubectl global flags", ["kubectl", "options"], ["--namespace", "--context", "--kubeconfig", "--request-timeout"]),
    ("kubectl wait", ["kubectl", "wait", "--help"], ["--for", "--timeout"]),
    ("kubectl delete", ["kubectl", "delete", "--help"], ["--ignore-not-found", "--wait"]),
    ("kubectl patch", ["kubectl", "patch", "--help"], ["--type", "--patch"]),
    ("kubectl rollout status", ["kubectl", "rollout", "status", "--help"], ["--timeout"]),
    ("kubectl create namespace", ["kubectl", "create", "namespace", "--help"], ["--dry-run"]),
    ("kubectl debug", ["kubectl", "debug", "--help"], ["--target", "--image", "--copy-to", "--container", "--profile", "--keep-labels", "--set-image"]),
    ("kubectl config", ["kubectl", "config", "--help"], []),
    ("terraform init", ["terraform", "init", "-help"], ["-backend", "-input"]),
    ("terraform plan", ["terraform", "plan", "-help"], ["-detailed-exitcode", "-lock", "-out", "-refresh-only", "-input"]),
    ("terraform apply", ["terraform", "apply", "-help"], ["-auto-approve", "-input"]),
    ("terraform show", ["terraform", "show", "-help"], ["-json"]),
    ("terraform test", ["terraform", "test", "-help"], []),
    ("helm upgrade", ["helm", "upgrade", "--help"], ["--install", "--version", "--wait", "--timeout", "--namespace", "--create-namespace", "--kube-context", "--set"]),
    ("helm repo add", ["helm", "repo", "add", "--help"], []),
    ("kind create cluster", ["kind", "create", "cluster", "--help"], ["--name", "--config", "--image"]),
    ("kind delete cluster", ["kind", "delete", "cluster", "--help"], ["--name"]),
    ("docker pull", ["docker", "pull", "--help"], ["--quiet"]),
    ("shellcheck", ["shellcheck", "--help"], ["--external-sources", "--source-path"]),
    ("etcdctl endpoint status", ["etcdctl", "endpoint", "status", "--help"], ["--cluster"]),
    ("etcdctl compact", ["etcdctl", "compact", "--help"], []),
    ("etcdctl defrag", ["etcdctl", "defrag", "--help"], []),
    ("etcdctl alarm", ["etcdctl", "alarm", "--help"], []),
    ("etcdctl alarm disarm", ["etcdctl", "alarm", "disarm", "--help"], []),
    ("etcdctl global flags", ["etcdctl", "options"], ["--endpoints", "--cacert", "--cert", "--key", "--write-out"]),
    ("etcdctl defrag cluster", ["etcdctl", "defrag", "--help"], ["--cluster"]),
]

# Commands whose subcommand must exist (the help call above succeeding is the check). Terraform and etcdctl print help with exit status 0 or 2.
OK_CODES = {0, 2}


def help_text(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return p.returncode, p.stdout + p.stderr


class TestCliFlags(unittest.TestCase):
    def test_every_documented_flag_exists_in_the_installed_tool(self):
        checked, skipped = [], []
        for label, cmd, flags in TABLE:
            with self.subTest(label):
                if not shutil.which(cmd[0]):
                    skipped.append(cmd[0])
                    continue
                code, text = help_text(cmd)
                self.assertIn(code, OK_CODES, f"{label}: help exited {code}: {text[:200]}")
                self.assertGreater(len(text), 40, f"{label}: no help text, is the subcommand real?")
                for f in flags:
                    self.assertRegex(text, r"(?<![\w-])" + re.escape(f) + r"(?![\w-])", f"{label}: flag {f} is not in this version's help")
                checked.append(label)
        self.assertTrue(checked or skipped)
        print(f"\nflags checked for {len(checked)} commands; skipped (not installed): {sorted(set(skipped)) or 'none'}")

    def test_table_has_no_duplicates(self):
        labels = [t[0] for t in TABLE]
        self.assertEqual(len(labels), len(set(labels)))

    def test_tool_versions_are_recorded_for_the_report(self):
        for tool, cmd in (("kubectl", ["kubectl", "version", "--client"]), ("terraform", ["terraform", "version"]), ("helm", ["helm", "version", "--short"]),
                          ("etcdctl", ["etcdctl", "version"])):
            if shutil.which(tool):
                code, text = help_text(cmd)
                self.assertTrue(re.search(r"\d+\.\d+", text), f"{tool}: no version in {text[:100]!r}")


if __name__ == "__main__":
    unittest.main()
