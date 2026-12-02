# Idle GPU cost: find it, show it per team, reap it safely

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes with the fake export (kind has no GPUs). Real DCGM metrics need GPU nodes; see docs/m1-free-path.md. Namespace: `ml` in the lab.

## Why

GPUs are the biggest line on an AI platform's bill, and a fleet where every GPU is allocated can still be mostly idle. FinOps and platform ads ask you to show waste per team and cut it without breaking real work.

## Steps

1. **Read the rules in `idle.py`.** SM activity, not GPU_UTIL, decides; idle must last a whole window; prefer `exported_pod` over the exporter's own `pod` label.
2. **Make data.** `python3 fake/make_samples.py > fake/samples.json` (a notebook, an 8-GPU training job that stops, a quiet server, a kept notebook).
3. **Report.** `python3 report.py fake/samples.json --rate 3.0`: the idle list, the plan (scale-to-zero, page-owner, report, skip) and team costs (allocated, used, idle cost).
4. **Dry run, then apply.** Add `--apply-plan` to see the two kubectl calls (annotate, scale to 0); `tests/functional.sh` applies them on kind.
5. **Alert.** `rules/gpu-idle.yaml`: GPUIdleHour on one hour of SM activity under 5%, and TeamGPUWasteHigh when a team uses under half its GPUs for 6 hours.
6. **Explain.** Acceptance item 4 out loud, then link to B63 (size commitments to the used baseline, not the allocated one).

## Cloud Foundation tie-back

Same as idle EC2 and unattached EBS reports in a landing zone: tags give the owner, a scheduled check finds waste, a warning goes out first, and only safe classes of resource are stopped automatically.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- AKS GPU observability guide (GPU_UTIL only shows kernel activity), dcgm-exporter issue 642, dev.to idle-GPU reaper and GPU cost posts, oneuptime exporter-label post: snippets in sweep cycle 44, not opened.
- OpenCost inference cost tracking and idle GPU cost figures: snippets in sweep cycle 26, not opened.
- Metric names, label names and thresholds: not checked.
