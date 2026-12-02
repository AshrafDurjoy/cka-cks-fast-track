# Acceptance criteria

## Checkpoint/restore estimator (B96)

- [x] ckpt_model.py estimates checkpoint size from GPU memory minus KV cache
- [x] ckpt_model.py estimates restore time from size, bandwidth and overhead
- [x] ckpt_model.py estimates cold start time from image pull and load
- [x] ckpt_model.py calculates break-even replica count
- [x] ckpt_model.py parses vLLM and SGLang metrics
- [x] ckpt_model.py compares scenarios and gives a recommendation
- [x] 21 unit tests pass
- [x] Integration test runs the module
- [x] Functional test validates recommendations
- [x] E2E test parses fixtures and runs the full pipeline
- [x] Dynamo Snapshot concepts note (concepts.md)
- [x] Tie to B66 warm pool in README

Status: not run (needs GPU for real checkpoint/restore)
