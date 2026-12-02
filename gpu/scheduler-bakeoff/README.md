# GPU scheduler bake-off: Kueue, Volcano and KAI on a fake fleet

Status: not run on a cluster (unit, integration, simulator and performance tests run on the build laptop).
Free on M1: yes. kwok fakes the GPU nodes, so no GPUs are needed. Namespace: `bakeoff`.

## Why

AI infrastructure interviews ask which batch scheduler you would pick and why. A good answer has numbers from your own workload, not a feature list. This lab makes those numbers on a laptop.

## Steps

1. **Make a trace.** `python3 trace.py --jobs 400 --seed 2 > trace.json`: training gangs of 8 to 64 GPUs and 1-GPU serving pods.
2. **Get a baseline.** `python3 sim.py trace.json --nodes 8`: strict FIFO vs backfill, with wait p50 and p95, use and big-job wait.
3. **Fake a fleet.** `python3 kwok_nodes.py --nodes 16 | kubectl apply -f -` after installing kwok (`install-arm.sh` does it).
4. **Run each arm.** Pin the versions, then `ARMS="kueue volcano kai" tests/e2e.sh`: one fresh kind cluster per arm, same trace, a comparison table.
5. **Read the result.** Compare the arms with each other and with the simulator; look at the big-job waits, not only the medians.
6. **Decide and explain.** Read `design/24-gpu-schedulers.md`, then do acceptance item 4 out loud.

## Cloud Foundation tie-back

Same as choosing between a central service-quota process and per-account limits in a landing zone: admission decides who may start, placement decides where, and you test the choice against real demand before rolling it out.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- Scheduler comparison guides and the kwok laptop comparison lab (snippets, sweep 65).
- kwok in-cluster install (kwok.sigs.k8s.io, opened in sweep 66).
- Volcano PodGroup and KAI field names, chart names, the kwok node annotation and the complete-after annotation: from memory, not checked.
