"""Tests for tools/helm4_check.py, written first. Run: python3 -m unittest discover -s tools/tests -t .
Status: run on the work Mac, offline. Helm 4 is not installed here (helm v3.17.3 is), so no command was run against Helm 4. The list of changes comes
from a Helm 3 to Helm 4 migration guide that was opened (computingforgeeks, 2026-11-30) plus search snippets for the registry login and the
atomic bug report; the Helm project's own release notes were not opened.
"""
import os
import subprocess
import sys
import tempfile
import time
import unittest

from tools import helm4_check as h4

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def codes(text):
    return sorted(f.code for f in h4.scan_text(text))


class Flags(unittest.TestCase):
    def test_atomic_on_upgrade_is_a_warning(self):
        f = h4.scan_text("helm upgrade --install app ./chart --atomic\n")
        self.assertEqual([(x.code, x.level) for x in f], [("atomic", "warn")])

    def test_atomic_on_install_is_an_error(self):
        f = h4.scan_text("helm install app ./chart --atomic --timeout 5m\n")
        self.assertEqual([(x.code, x.level) for x in f], [("atomic", "error")])

    def test_force_on_upgrade_is_a_warning(self):
        self.assertEqual(codes("helm upgrade app ./chart --force\n"), ["force"])

    def test_force_on_other_commands_is_ignored(self):
        self.assertEqual(codes("helm repo add --force-update x https://example.invalid\n"), [])

    def test_force_replace_is_fine(self):
        self.assertEqual(codes("helm upgrade app ./chart --force-replace --rollback-on-failure\n"), [])

    def test_version_client_flag_removed(self):
        f = h4.scan_text("helm version --client\n")
        self.assertEqual([(x.code, x.level) for x in f], [("version-client", "error")])

    def test_version_without_flag_is_fine(self):
        self.assertEqual(codes("helm version --short\n"), [])

    def test_repo_add_no_update_removed(self):
        self.assertEqual(codes("helm repo add bitnami https://charts.example.invalid --no-update\n"), ["repo-no-update"])

    def test_status_show_flags_removed(self):
        self.assertEqual(codes("helm status app --show-resources\n"), ["status-show"])
        self.assertEqual(codes("helm status app --show-desc\n"), ["status-show"])

    def test_wait_is_an_info_not_a_failure(self):
        f = h4.scan_text("helm upgrade --install app ./chart --wait --timeout 5m\n")
        self.assertEqual([(x.code, x.level) for x in f], [("wait", "info")])

    def test_wait_for_jobs_still_one_info(self):
        self.assertEqual(codes("helm upgrade --install app ./chart --wait --wait-for-jobs\n"), ["wait"])


class PostRenderer(unittest.TestCase):
    def test_path_is_flagged(self):
        self.assertEqual(codes("helm template app ./chart --post-renderer ./kustomize.sh\n"), ["post-renderer-path"])

    def test_absolute_path_is_flagged(self):
        self.assertEqual(codes("helm install app ./chart --post-renderer=/usr/local/bin/pr\n"), ["post-renderer-path"])

    def test_plugin_name_is_fine(self):
        self.assertEqual(codes("helm install app ./chart --post-renderer kustomize\n"), [])


class Registry(unittest.TestCase):
    def test_login_with_scheme(self):
        self.assertEqual(codes("helm registry login https://registry.example.invalid -u me\n"), ["registry-login-url"])

    def test_login_with_oci_scheme(self):
        self.assertEqual(codes("helm registry login oci://registry.example.invalid\n"), ["registry-login-url"])

    def test_login_with_path(self):
        self.assertEqual(codes("helm registry login registry.example.invalid/team -u me\n"), ["registry-login-url"])

    def test_login_with_domain_only_is_fine(self):
        self.assertEqual(codes("helm registry login registry.example.invalid -u me --password-stdin\n"), [])

    def test_login_with_port_is_fine(self):
        self.assertEqual(codes("helm registry login localhost:5000 --insecure\n"), [])

    def test_plain_http_registry_without_flag(self):
        self.assertEqual(codes("helm pull oci://localhost:5000/charts/app --version 1.0.0\n"), ["oci-plain-http"])

    def test_plain_http_registry_with_flag_is_fine(self):
        self.assertEqual(codes("helm push app-1.0.0.tgz oci://localhost:5000/charts --plain-http\n"), [])

    def test_remote_oci_registry_is_not_flagged_as_plain_http(self):
        self.assertEqual(codes("helm pull oci://registry-1.example.invalid/charts/app\n"), [])


class Parsing(unittest.TestCase):
    def test_continuation_lines_are_joined(self):
        text = "helm upgrade --install app ./chart \\\n  --atomic \\\n  --timeout 5m\n"
        f = h4.scan_text(text)
        self.assertEqual([x.code for x in f], ["atomic"])
        self.assertEqual(f[0].line, 1)

    def test_line_number_is_the_first_line(self):
        text = "echo hi\n\nhelm install app ./chart --atomic\n"
        self.assertEqual(h4.scan_text(text)[0].line, 3)

    def test_comment_lines_are_skipped(self):
        self.assertEqual(codes("# helm install app ./chart --atomic\n"), [])

    def test_prose_without_a_helm_command_is_skipped(self):
        self.assertEqual(codes("The --atomic flag was renamed in the new release.\n"), [])

    def test_helm_inside_a_longer_word_is_skipped(self):
        self.assertEqual(codes("kubehelm install --atomic\n"), [])

    def test_command_after_a_pipe_or_and(self):
        self.assertEqual(codes("kubectl get ns && helm install app ./chart --atomic\n"), ["atomic"])

    def test_two_commands_one_line_are_each_checked(self):
        self.assertEqual(codes("helm version --client; helm status app --show-desc\n"), ["status-show", "version-client"])

    def test_markdown_code_line_with_prompt(self):
        self.assertEqual(codes("$ helm install app ./chart --atomic\n"), ["atomic"])

    def test_empty_text(self):
        self.assertEqual(h4.scan_text(""), [])


class Files(unittest.TestCase):
    def test_scan_path_reads_scripts_markdown_yaml_and_makefiles(self):
        with tempfile.TemporaryDirectory() as d:
            for name, body in (("a.sh", "helm install x ./c --atomic\n"), ("b.md", "```\nhelm version --client\n```\n"),
                               ("c.yaml", "run: helm status x --show-desc\n"), ("Makefile", "\thelm upgrade x ./c --force\n"),
                               ("d.bin", "helm install x ./c --atomic\n")):
                with open(os.path.join(d, name), "w") as fh:
                    fh.write(body)
            found = h4.scan_path(d)
            self.assertEqual(sorted(os.path.basename(f.path) for f in found), ["Makefile", "a.sh", "b.md", "c.yaml"])

    def test_hidden_and_vendor_directories_are_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            for sub in (".git", "node_modules", "vendor"):
                os.makedirs(os.path.join(d, sub))
                with open(os.path.join(d, sub, "x.sh"), "w") as fh:
                    fh.write("helm install x ./c --atomic\n")
            self.assertEqual(h4.scan_path(d), [])

    def test_single_file_path(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.sh")
            with open(p, "w") as fh:
                fh.write("helm install x ./c --atomic\n")
            self.assertEqual(len(h4.scan_path(p)), 1)

    def test_missing_path_raises(self):
        with self.assertRaises(FileNotFoundError):
            h4.scan_path("/nonexistent/path")

    def test_large_input_is_fast(self):
        text = "".join(f"helm upgrade --install app{i} ./chart --atomic --timeout 5m\n" for i in range(20000))
        t = time.time()
        h4.scan_text(text)
        self.assertLess(time.time() - t, 3.0)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "helm4_check.py"), *args], capture_output=True, text=True, cwd=ROOT)
        return p.returncode, p.stdout

    def test_exit_one_on_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "x.sh"), "w") as fh:
                fh.write("helm version --client\n")
            rc, out = self.run_cli(d)
            self.assertEqual(rc, 1)
            self.assertIn("version-client", out)

    def test_exit_zero_with_only_warnings_and_info(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "x.sh"), "w") as fh:
                fh.write("helm upgrade --install x ./c --atomic --wait\n")
            rc, out = self.run_cli(d)
            self.assertEqual(rc, 0)
            self.assertIn("warn atomic", out)

    def test_strict_makes_warnings_fail(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "x.sh"), "w") as fh:
                fh.write("helm upgrade --install x ./c --atomic\n")
            self.assertEqual(self.run_cli("--strict", d)[0], 1)

    def test_no_arguments_is_exit_two(self):
        self.assertEqual(self.run_cli()[0], 2)

    def test_missing_path_is_exit_two(self):
        self.assertEqual(self.run_cli("/nonexistent/path")[0], 2)


if __name__ == "__main__":
    unittest.main()
