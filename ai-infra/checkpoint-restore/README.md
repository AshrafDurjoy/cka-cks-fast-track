# Checkpoint/restore for inference cold start

Estimates checkpoint size, restore time, and break-even replica count for NVIDIA Dynamo Snapshot style checkpoint/restore versus cold start on Kubernetes.

## Files

| File | Purpose |
| --- | --- |
| ckpt_model.py | Estimator: checkpoint size, restore time, cold start, break-even, metrics parsing |
| concepts.md | Dynamo Snapshot concepts: CRIU, cuda-checkpoint, quiesce hooks, GPU Memory Service |
| tests/test_ckpt_model.py | 21 unit tests |
| tests/integration.sh | Runs the module |
| tests/functional.sh | Validates recommendations |
| tests/e2e.sh | Parses fixtures and runs the full pipeline |
| tests/fixtures/ | vLLM and SGLang metrics for testing |
| acceptance.md | Acceptance checklist |

## Run

```bash
python3 ckpt_model.py                      # Example comparison
python3 tests/test_ckpt_model.py           # Unit tests
bash tests/integration.sh                  # Integration test
bash tests/functional.sh                   # Functional test
bash tests/e2e.sh                          # E2E test
```

## Example output

```
=== Checkpoint/Restore vs Cold Start ===

Scenario 1: 7B model on gp3 (6 GB/s)
  Cold start: 121.44s
  Restore: 2.4s
  Speedup: 50.6x
  Break-even replicas: 2
  Recommendation: Use checkpoint/restore
```

## Tie to other items

- **B66 (predictive scaling)**: Checkpoint/restore replaces pre-pull when restore < pull
- **B61 (serving upgrade)**: Checkpoint can accelerate canary rollout
- **B87 (image pull model)**: Provides the cold start baseline to compare against

## Sources

Findings from 3-hour loop cycle 1 (snippets, pages not opened):

- NVIDIA Dynamo Snapshot shrinks Qwen3-0.6B checkpoint from 190 GB to 6 GB by releasing KV cache
- Restores gpt-oss-120b in under 5 seconds with striped NVMe
- EKS NVRx recovers injected GPU faults in 10 to 17 seconds
- Cold start for inference on Kubernetes: 3 to 8 minutes typical

Status: not run (needs GPU for real checkpoint/restore)
