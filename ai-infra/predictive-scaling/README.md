# Scale before the spike: predictive GPU capacity

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes (Python, KEDA on kind, CPU stand-in server, pause pods). Real GPU lead times need paid nodes; see docs/m1-free-path.md. Namespace: `predictive-lab`.

## Why

A GPU replica can take 5 minutes or more to serve its first request, so reactive autoscaling adds capacity after users already saw errors (CNCF blog, sweep 49). Inference platform interviews ask how you stay ahead of known peaks without paying for idle GPUs all day.

## Steps

1. **Measure lead time.** Fill `lead_time.stages(...)` with your numbers: provision, bootstrap, image pull, weights, warm-up. Note what a warm node and a cached image remove.
2. **Compare plans.** `python3 forecast.py --weeks 3 --per-replica 10`: reactive vs predictive (same hour last week, ordered one lead time early), with short hours and replica-hours.
3. **Export.** Feed tomorrow's 24-hour plan to `export.py --lead-min 10 --baseline 1` to get KEDA cron triggers.
4. **Run on kind.** Pin `KEDA_CHART_VERSION`, then `tests/e2e.sh`: the server, a cron window plus a CPU trigger, and a warm pool of low-priority pause pods.
5. **Watch preemption.** `verify.sh` scales the server to 6; on a tight cluster the placeholders are preempted so real pods start without waiting for a node.
6. **Explain it.** Acceptance item 4 out loud. Mention the cost: predictive spends a few percent more replica-hours to remove the short hours.

## Cloud Foundation tie-back

Same as scheduled scaling for EC2 Auto Scaling groups before a business day, plus a target-tracking policy for surprises: schedule the known, react to the unknown, and keep the AMI baked so instances start fast.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- KEDA v2.21 cron scaler docs (keda.sh, opened in sweep 58): fields, moving-minimum behaviour, scale-to-zero advice, cooldown default.
- GPU cold start stages and figures (snippets, sweep 57) and predictive GPU autoscaling (CNCF blog snippet, sweep 49): not opened.
- PriorityClass preemptionPolicy, the pause image tag and KEDA HPA naming: from memory, not checked.
