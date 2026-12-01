"""Tests for the promotion gate, with a fake model registry. Written before promote.py. Status: not run.

Run: python3 ai-infra/mlops/tests/test_promote.py   (stdlib only, no MLflow)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import promote  # noqa: E402


class FakeRegistry:
    """Mimics the few MLflow calls promote.py makes: aliases to versions, metrics per version."""

    def __init__(self, aliases, metrics):
        self.aliases, self.metrics, self.moves = dict(aliases), metrics, []

    def version_for(self, model, alias):
        return self.aliases.get(alias)

    def metric(self, model, version, name):
        return self.metrics[version][name]

    def set_alias(self, model, alias, version):
        self.aliases[alias] = version
        self.moves.append((alias, version))


class Promote(unittest.TestCase):
    def test_better_candidate_is_promoted(self):
        reg = FakeRegistry({"staging": "3", "production": "2"}, {"3": {"rmse": 0.8}, "2": {"rmse": 1.0}})
        out = promote.promote(reg, "demo-model", metric="rmse", lower_is_better=True)
        self.assertTrue(out["promoted"])
        self.assertEqual(reg.aliases["production"], "3")
        self.assertEqual(reg.aliases["previous"], "2")  # one-step rollback target

    def test_worse_candidate_is_kept_out(self):
        reg = FakeRegistry({"staging": "3", "production": "2"}, {"3": {"rmse": 1.2}, "2": {"rmse": 1.0}})
        out = promote.promote(reg, "demo-model", metric="rmse", lower_is_better=True)
        self.assertFalse(out["promoted"])
        self.assertEqual(reg.aliases["production"], "2")
        self.assertEqual(reg.moves, [])

    def test_min_improvement_required(self):
        reg = FakeRegistry({"staging": "3", "production": "2"}, {"3": {"rmse": 0.999}, "2": {"rmse": 1.0}})
        out = promote.promote(reg, "demo-model", metric="rmse", lower_is_better=True, min_gain=0.01)
        self.assertFalse(out["promoted"])

    def test_first_model_goes_to_production(self):
        reg = FakeRegistry({"staging": "1"}, {"1": {"rmse": 2.0}})
        out = promote.promote(reg, "demo-model", metric="rmse", lower_is_better=True)
        self.assertTrue(out["promoted"])
        self.assertEqual(reg.aliases["production"], "1")

    def test_no_candidate_is_an_error(self):
        reg = FakeRegistry({"production": "2"}, {"2": {"rmse": 1.0}})
        with self.assertRaises(promote.NoCandidate):
            promote.promote(reg, "demo-model", metric="rmse", lower_is_better=True)

    def test_higher_is_better_metrics(self):
        reg = FakeRegistry({"staging": "3", "production": "2"}, {"3": {"accuracy": 0.95}, "2": {"accuracy": 0.9}})
        self.assertTrue(promote.promote(reg, "demo-model", metric="accuracy", lower_is_better=False)["promoted"])


if __name__ == "__main__":
    unittest.main()
