# MLOps: track, register, gate and serve a model (backlog B40)

Lab: kind-cka on the M1, CPU only. Free. Namespace `ai-mlops-01`.
Status: not run. The promotion gate has 6 passing tests with a fake registry; MLflow, scikit-learn and the cluster were not run. MLflow API names and the image tag are not checked.

## Scenario

MLOps or ML platform work is required in 2 ads and nice-to-have in 3 (`docs/research/ads.md`). A team trains models by hand and copies files to production. Give them a registry: every training run logged, every model versioned, and production moved only by a gate that compares metrics, with a one-step rollback.

## Solution

```bash
python3 ai-infra/mlops/tests/test_promote.py
kubectl apply -f ai-infra/mlops/mlflow.yaml
kubectl -n ai-mlops-01 port-forward svc/mlflow 5000 &
pip install mlflow==2.19.0 scikit-learn          # versions not checked
export MLFLOW_TRACKING_URI=http://localhost:5000
python3 ai-infra/mlops/train.py --alpha 1.0       # version 1 @staging
python3 ai-infra/mlops/promote.py --metric rmse --lower-is-better   # first model: goes to @production
python3 ai-infra/mlops/train.py --alpha 50        # worse model, version 2 @staging
python3 ai-infra/mlops/promote.py --metric rmse --lower-is-better   # refused, production stays at 1
kubectl -n ai-mlops-01 rollout status deploy/demo-model
kubectl -n ai-mlops-01 port-forward svc/demo-model 8080 &
curl -s localhost:8080/invocations -H 'Content-Type: application/json' -d '{"inputs": [[0,0,0,0,0,0,0,0]]}'
```

## Explanation

| Part | Job |
| --- | --- |
| Tracking server | Every run's parameters, metrics and artifacts in one place |
| Model registry | Versions per model name; aliases (`staging`, `production`, `previous`) point at versions |
| `promote.py` gate | Moves `production` only when the candidate beats it by more than `min_gain`; saves `previous` for rollback |
| Serving by alias | The server loads `models:/demo-model@production`, so a promotion plus a restart is the deploy |
| Rollback | Point `production` back at `previous` and restart |

Next step for scale: KServe `InferenceService` with the MLflow model format and object storage for artifacts (not built here; `kserve/kserve` examples in `docs/enterprise-patterns.md`).

## Break it and redo

1. Promote with `--min-gain 1000` and see the gate refuse a better model.
2. Roll back by hand: `MlflowClient().set_registered_model_alias("demo-model", "production", <previous>)`, restart, and call the endpoint.
3. Add a data check before training (row count, no nulls) and fail the run when it breaks.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same as promoting a Terraform module version through environments: an immutable artifact, a gate with evidence, an alias that says what is live, and a recorded previous version to roll back to.

## Sources

- MLflow docs (tracking server, model registry aliases, `mlflow models serve`), scikit-learn docs, KServe docs: not opened this cycle, not checked.
