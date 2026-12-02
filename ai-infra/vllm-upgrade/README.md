# Serving engine upgrade drill

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: the checker, the gate and the CPU canary drill on kind. The real vLLM rollout needs a paid GPU node; see docs/m1-free-path.md. Namespace: `vllm-upgrade`.

## Why

Engines like vLLM ship breaking releases often (0.33 moved to CUDA 13 only). Upgrading the engine on a big GPU fleet without an outage is a core inference platform skill, and an interview favourite.

## Steps

1. **Check compatibility.** `python3 compat.py vllm-0.33.0 --driver 550 --gpu hopper`. Read `compat.yaml`: the model (native, minor version, forward) is checked against NVIDIA's guide; the numbers are a teaching table.
2. **Read the runbook.** `upgrade-runbook.md`: breaks, per-pool checks, driver changes on their own, memory flag, warm capacity, startup probes, baseline.
3. **Know the gate.** `gate.py`: p95 within 10%, eval score within 1 point, errors under 1%, enough requests, steps 5, 25, 50, 100.
4. **Run the drill on kind.** Pin `ARGO_ROLLOUTS_VERSION`, run `tests/e2e.sh`: the CPU stand-in v2 is 400 ms slower, the Job analysis (`cpu-demo/probe.py`) fails, the Rollout aborts.
5. **Read the GPU version.** `rollout.yaml` is the same shape with Prometheus analysis on vLLM metrics (names not checked).
6. **Explain it.** Acceptance item 4 out loud.

## Cloud Foundation tie-back

Same as an AMI or EKS version rollout across a landing zone: check compatibility per account, bake and pre-pull, roll out in waves with automatic health gates, and keep the old version until the new one has a clean week.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- NVIDIA CUDA Compatibility guide (opened, sweep 47); vLLM 0.33 coverage (sweep 30); vLLM metrics docs (sweep 48); GPU upgrade checklist, GPU Operator 26.7 and postmortem snippets (sweep 49). See `upgrade-runbook.md`.
- Argo Rollouts field names and status fields: from memory and `observability/rollouts`, not checked.
