"""Unit tests for the attestation policy and the CI template. Written before both. Status: not run.

Run: python3 security/attestations/tests/test_policy.py   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUER = "https://token.actions.githubusercontent.com"


def load(name):
    with open(os.path.join(HERE, name)) as f:
        return [d for d in yaml.safe_load_all(f) if d]


@unittest.skipUnless(yaml, "PyYAML not installed")
class Policy(unittest.TestCase):
    def setUp(self):
        self.pol = load("require-attestations.yaml")[0]
        self.rule = self.pol["spec"]["rules"][0]["verifyImages"][0]

    def test_enforced_and_fails_closed(self):
        self.assertEqual(self.pol["spec"]["validationFailureAction"], "Enforce")
        self.assertFalse(self.pol["spec"].get("failurePolicy", "Fail") == "Ignore")

    def test_keyless_signature_pins_workflow_and_issuer(self):
        kl = self.rule["attestors"][0]["entries"][0]["keyless"]
        self.assertEqual(kl["issuer"], ISSUER)
        self.assertIn("/.github/workflows/", kl["subject"])
        self.assertIn("@refs/heads/main", kl["subject"])

    def test_requires_both_sbom_and_provenance(self):
        types = {a["type"] for a in self.rule["attestations"]}
        self.assertIn("https://spdx.dev/Document", types)
        self.assertTrue(any(t.startswith("https://slsa.dev/provenance/") for t in types))

    def test_provenance_condition_checks_the_builder(self):
        prov = [a for a in self.rule["attestations"] if "slsa.dev" in a["type"]][0]
        cond = prov["conditions"][0]["all"][0]
        self.assertIn("github.com/AshrafDurjoy", str(cond["value"]))

    def test_digest_is_pinned_after_verification(self):
        self.assertTrue(self.rule.get("mutateDigest"))
        self.assertTrue(self.rule.get("verifyDigest", True))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Workflow(unittest.TestCase):
    def setUp(self):
        self.wf = load("ci-sign-attest.yml")[0]
        self.steps = self.wf["jobs"]["release"]["steps"]
        self.text = yaml.safe_dump(self.wf)

    def test_oidc_token_permission_for_keyless_signing(self):
        perms = self.wf["jobs"]["release"]["permissions"]
        self.assertEqual(perms["id-token"], "write")
        self.assertEqual(perms["packages"], "write")
        self.assertEqual(perms.get("contents"), "read")

    def test_sign_and_attest_by_digest_not_tag(self):
        runs = " ".join(s.get("run", "") for s in self.steps)
        self.assertIn("cosign sign", runs)
        self.assertIn("cosign attest", runs)
        self.assertIn("@${DIGEST}", runs)
        self.assertNotIn(":latest", runs)

    def test_sbom_and_provenance_both_attached(self):
        runs = " ".join(s.get("run", "") for s in self.steps)
        self.assertIn("--type spdxjson", runs)
        self.assertIn("--type slsaprovenance", runs)

    def test_actions_pinned_to_a_version(self):
        for s in self.steps:
            if "uses" in s:
                self.assertRegex(s["uses"], r"@v\d")


if __name__ == "__main__":
    unittest.main()
