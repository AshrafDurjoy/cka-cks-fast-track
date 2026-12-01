# Acceptance and test map: B61 serving engine upgrade drill

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1; the GPU path needs a paid GPU node.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Compatibility and gate (12); manifests, demo server and probe (6) | `python3 ai-infra/vllm-upgrade/tests/test_upgrade.py`, `test_rollout.py` | Build laptop | Pass |
| Integration | compat CLI cases, gate fixture, YAML, runbook sections | `ai-infra/vllm-upgrade/tests/integration.sh` | Build laptop | Pass |
| Functional | A slow v2 fails the Job analysis and is aborted; stable stays v1 | `ai-infra/vllm-upgrade/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Install Argo Rollouts, ConfigMap, functional drill | `ARGO_ROLLOUTS_VERSION=<pinned> ai-infra/vllm-upgrade/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 checks and judgements under 1 s; canary p95 under 300 ms | `test_upgrade.py`; `probe.py` in the analysis | Build laptop; M1 | Pass; not run |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | vLLM 0.33 and an H100 node on driver 550 | you run the check | it says forward compatibility package or driver upgrade | `python3 compat.py vllm-0.33.0 --driver 550 --gpu hopper` |
| 2 | a canary 25% slower at the 25% step | the gate judges | rollback at 25 | `tests/integration.sh` |
| 3 | the kind drill | v2 adds 400 ms | the Rollout aborts and stable serves v1 | `tests/functional.sh` |
| 4 | an interviewer asks "how do you upgrade the inference engine for 2,000 GPUs?" | you answer in 5 minutes | pre-flight per pool, separate driver changes, warm capacity, canary steps with automatic analysis and eval, rollback, write-up | `upgrade-runbook.md`, spoken |
