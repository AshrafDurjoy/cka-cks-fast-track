"""Promotion gate: move the 'production' alias to the 'staging' version only if it is better.
Status: not run against MLflow. The decision logic is tested with a fake registry.

  MLFLOW_TRACKING_URI=http://localhost:5000 python3 promote.py --model demo-model --metric rmse --lower-is-better
"""

import argparse


class NoCandidate(Exception):
    pass


def promote(reg, model, metric, lower_is_better, min_gain=0.0):
    cand = reg.version_for(model, "staging")
    if cand is None:
        raise NoCandidate(f"{model} has no 'staging' alias")
    prod = reg.version_for(model, "production")
    cand_score = reg.metric(model, cand, metric)
    if prod is None:
        reg.set_alias(model, "production", cand)
        return {"promoted": True, "version": cand, "reason": "first production model"}
    prod_score = reg.metric(model, prod, metric)
    gain = (prod_score - cand_score) if lower_is_better else (cand_score - prod_score)
    if gain <= min_gain:
        return {"promoted": False, "version": prod,
                "reason": f"candidate {metric}={cand_score} not better than {prod_score} by more than {min_gain}"}
    reg.set_alias(model, "previous", prod)
    reg.set_alias(model, "production", cand)
    return {"promoted": True, "version": cand, "reason": f"{metric} {prod_score} -> {cand_score}"}


class MlflowRegistry:
    """Thin wrapper over MlflowClient (method names from memory of MLflow 2.x, not checked)."""

    def __init__(self):
        from mlflow.tracking import MlflowClient
        self.c = MlflowClient()

    def version_for(self, model, alias):
        try:
            return self.c.get_model_version_by_alias(model, alias).version
        except Exception:
            return None

    def metric(self, model, version, name):
        run_id = self.c.get_model_version(model, version).run_id
        return self.c.get_run(run_id).data.metrics[name]

    def set_alias(self, model, alias, version):
        self.c.set_registered_model_alias(model, alias, version)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="demo-model")
    ap.add_argument("--metric", default="rmse")
    ap.add_argument("--lower-is-better", action="store_true")
    ap.add_argument("--min-gain", type=float, default=0.0)
    a = ap.parse_args()
    print(promote(MlflowRegistry(), a.model, a.metric, a.lower_is_better, a.min_gain))
