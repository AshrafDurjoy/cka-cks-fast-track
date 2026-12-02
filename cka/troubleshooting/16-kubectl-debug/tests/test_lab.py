"""Static tests for the kubectl debug lab, written before the scripts. Status: run on the work Mac with no cluster.

What they check: the YAML inside setup.sh and solution.sh parses and says what the lesson needs (an image with no shell, a mount path that
differs between the broken and the fixed pod, a ConfigMap key that matches the command), and every kubectl debug flag the scripts and
README use really exists in this machine's kubectl (`kubectl debug --help`, which works offline). The pause image having no shell, and
the pod crashing at runtime, are not checked here.

Run: python3 cka/troubleshooting/16-kubectl-debug/tests/test_lab.py   (needs PyYAML)
"""

import os
import re
import shutil
import subprocess
import unittest

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(HERE, name)) as f:
        return f.read()


def heredoc_docs(text):
    out = []
    for m in re.finditer(r"<<'YAML'\n(.*?)\nYAML\n", text, re.S):
        out += [d for d in yaml.safe_load_all(m.group(1)) if d]
    return out


def by_name(docs):
    return {d["metadata"]["name"]: d for d in docs}


class TestSetup(unittest.TestCase):
    def setUp(self):
        self.docs = by_name(heredoc_docs(read("setup.sh")))

    def test_nosh_uses_the_pause_image_which_has_no_shell(self):
        self.assertTrue(self.docs["nosh"]["spec"]["containers"][0]["image"].startswith("registry.k8s.io/pause:"))
        self.assertNotIn("command", self.docs["nosh"]["spec"]["containers"][0])

    def test_crashy_reads_a_path_it_does_not_mount(self):
        c = self.docs["crashy"]["spec"]["containers"][0]
        self.assertIn("/config/app.conf", " ".join(c["command"]))
        self.assertEqual(c["volumeMounts"][0]["mountPath"], "/cfg")

    def test_the_config_map_holds_the_file_the_command_reads(self):
        self.assertIn("app.conf", self.docs["app-config"]["data"])
        self.assertEqual(self.docs["crashy"]["spec"]["volumes"][0]["configMap"]["name"], "app-config")

    def test_image_is_pinned(self):
        for n in ("nosh", "crashy"):
            self.assertNotIn(":latest", self.docs[n]["spec"]["containers"][0]["image"])


class TestSolution(unittest.TestCase):
    def test_fixed_pod_mounts_where_the_command_reads(self):
        docs = by_name(heredoc_docs(read("solution.sh")))
        c = docs["crashy"]["spec"]["containers"][0]
        self.assertEqual(c["volumeMounts"][0]["mountPath"], "/config")
        self.assertIn("/config/app.conf", " ".join(c["command"]))

    def test_solution_uses_an_ephemeral_container_not_a_restart(self):
        s = read("solution.sh")
        self.assertIn("debug nosh", s)
        self.assertIn("--target=pause", s)

    def test_the_two_scripts_agree_on_names(self):
        for f in ("setup.sh", "verify.sh", "solution.sh", "reset.sh"):
            self.assertIn("cka-ts-16", read(f))


class TestKubectlFlags(unittest.TestCase):
    @unittest.skipUnless(shutil.which("kubectl"), "kubectl is not installed")
    def test_every_debug_flag_used_exists(self):
        help_text = subprocess.run(["kubectl", "debug", "--help"], capture_output=True, text=True).stdout
        used = set()
        for f in ("setup.sh", "verify.sh", "solution.sh", "README.md"):
            for line in read(f).splitlines():
                if "kubectl" in line and "debug" in line or line.strip().startswith("kc") and " debug " in line:
                    used |= set(re.findall(r"(?<![\w-])(--[a-z][a-z-]+)", line))
        self.assertTrue({"--target", "--image"} <= used, used)
        for flag in used:
            if flag in ("--wait", "--timeout", "--for", "--ignore-not-found", "--namespace", "--help"):
                continue
            self.assertIn(flag, help_text, f"{flag} is not a kubectl debug flag here")

    @unittest.skipUnless(shutil.which("kubectl"), "kubectl is not installed")
    def test_copy_to_and_profile_exist(self):
        h = subprocess.run(["kubectl", "debug", "--help"], capture_output=True, text=True).stdout
        for flag in ("--copy-to", "--profile", "--target", "--image", "--container", "--keep-labels", "--share-processes"):
            self.assertIn(flag, h)

    @unittest.skipUnless(shutil.which("kubectl"), "kubectl is not installed")
    def test_help_text_backs_the_readme_claims(self):
        h = subprocess.run(["kubectl", "debug", "--help"], capture_output=True, text=True).stdout
        self.assertIn("--keep-labels=false", h)          # a copy drops the original labels unless asked
        self.assertIn("--target", h)
        for profile in ("legacy", "general", "baseline", "netadmin", "restricted", "sysadmin"):
            self.assertIn(profile, h)
        self.assertIn("node/mynode", h)                   # the node debugging form


class TestReadme(unittest.TestCase):
    def test_readme_walks_the_same_steps(self):
        r = read("README.md")
        for needle in ("kubectl debug", "--target", "--copy-to", "ephemeral", "CrashLoopBackOff", "answer.txt"):
            self.assertIn(needle, r)
        self.assertNotIn("\u2014", r)


if __name__ == "__main__":
    unittest.main()
