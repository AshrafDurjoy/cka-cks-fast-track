# Serving engine upgrade runbook (vLLM or similar)

Status: not run. Use with `compat.py`, `gate.py`, `rollout.yaml` and the kind drill in `cpu-demo/`. Facts from sweeps are marked; numbers are not checked.

## Before (pre-flight)

1. **Read the release notes for breaks.** vLLM 0.33 (2 November 2026): CUDA 13.0 only wheels and images, PyTorch 2.14, Model Runner V2, three features removed (sweep 30, snippet). Grep your launch args for every removed or renamed flag.
2. **Check every node pool.** `python3 compat.py <engine> --driver <driver major> --gpu <generation>` per pool. "forward" means you need the `cuda-compat` package in the image or a driver upgrade; "minor-version" means test the features you use (NVIDIA CUDA Compatibility guide, opened in sweep 47).
3. **Driver and operator order.** If the driver must move, upgrade a separate node pool first (blue/green), with the GPU Operator and device plugin versions that match; GPU Operator 26.7 (21 August 2026) also manages the NVIDIA DRA driver (sweep 49, snippet). Never upgrade drivers and the engine in the same step.
4. **Memory defaults.** vLLM serve takes nearly all GPU memory by default (NVIDIA release notes snippet, sweep 30). Set `--gpu-memory-utilization` explicitly so a sidecar or a second model does not OOM after the upgrade.
5. **Warm capacity.** GPU nodes take several times longer than CPU nodes to come up (driver and firmware init, sweep 49, snippet) and model weights take minutes to pull. Pre-pull the new image and add surge capacity before the canary.
6. **Probes.** Use a startupProbe for model load so liveness does not kill a pod that is still loading weights (postmortem pattern, sweep 49).
7. **Baseline.** Record p95 end-to-end latency, TTFT, error rate and an eval score on the old version under real traffic.

## During

1. Change the image tag in `rollout.yaml` (one change only).
2. Watch each step: 5%, 25%, 50%, 100%. The AnalysisTemplate aborts on p95 more than 10% worse or errors at 1% or more; `gate.py` applies the same rules offline to exported numbers, plus the eval score.
3. Hold (do not promote by hand) if a step has too little traffic to judge.

## Rollback

- Automatic: a failed analysis aborts the Rollout and traffic returns to stable.
- Manual: `kubectl argo rollouts abort vllm -n vllm-upgrade`, then `kubectl argo rollouts undo vllm -n vllm-upgrade`.
- If a driver change was involved, move workloads back to the old node pool, which you kept until the new one had a clean week.

## After

Write down: what changed, the canary numbers per step, any flag you had to change, and the next engine version's known breaks.

## Sources

- NVIDIA CUDA Compatibility guide (opened, sweep 47).
- vLLM 0.33 release coverage and NVIDIA vLLM release notes (snippets, sweep 30); Qovery CUDA 13 migration checklist, GPU Smith GPU Operator 26.7 note, CNCF predictive GPU autoscaling blog, Kubernetes outage postmortem collection (snippets, sweep 49).
