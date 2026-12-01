"""Tests for the alert triage service, with a fake model. Written before triage.py. Status: not run.

Run: python3 ai-infra/aiops/tests/test_triage.py   (stdlib only, no model, no cluster)
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import triage  # noqa: E402

ALERT = {
    "status": "firing",
    "labels": {"alertname": "PodRestarting", "namespace": "shop", "pod": "web-1", "severity": "warning"},
    "annotations": {"summary": "web-1 restarted 5 times", "runbook": "observability/runbooks/pod-restarting.md"},
}


class FakeModel:
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return self.reply


class Triage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "observability/runbooks"))
        with open(os.path.join(self.root, "observability/runbooks/pod-restarting.md"), "w") as f:
            f.write("# Pod restarting\nCheck kubectl logs --previous first.\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_prompt_has_alert_runbook_and_events(self):
        rb = triage.load_runbook(ALERT["annotations"]["runbook"], self.root)
        p = triage.build_prompt(ALERT, rb, ["Back-off restarting failed container"])
        self.assertIn("PodRestarting", p)
        self.assertIn("kubectl logs --previous", p)
        self.assertIn("Back-off restarting", p)
        self.assertIn("SEVERITY:", p)  # asks for the fixed output format

    def test_runbook_outside_the_folder_is_refused(self):
        self.assertEqual(triage.load_runbook("../../etc/passwd", self.root), triage.NO_RUNBOOK)
        self.assertEqual(triage.load_runbook("observability/runbooks/missing.md", self.root), triage.NO_RUNBOOK)

    def test_parse_reply(self):
        r = triage.parse_reply("SEVERITY: high\nLIKELY CAUSE: bad config\nNEXT STEP: roll back")
        self.assertEqual(r, {"severity": "high", "cause": "bad config", "next": "roll back"})
        self.assertEqual(triage.parse_reply("rambling")["severity"], "unknown")

    def test_triage_only_firing_alerts(self):
        model = FakeModel("SEVERITY: medium\nLIKELY CAUSE: crash loop\nNEXT STEP: read previous logs")
        payload = {"alerts": [ALERT, dict(ALERT, status="resolved")]}
        out = triage.triage(payload, model, lambda alert: ["event"], self.root)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["alert"], "PodRestarting")
        self.assertEqual(out[0]["next"], "read previous logs")
        self.assertEqual(len(model.prompts), 1)

    def test_model_failure_still_returns_the_alert(self):
        def broken(_):
            raise OSError("model down")
        out = triage.triage({"alerts": [ALERT]}, broken, lambda a: [], self.root)
        self.assertEqual(out[0]["severity"], "unknown")
        self.assertIn("model down", out[0]["cause"])


if __name__ == "__main__":
    unittest.main()
