# Multi-node serving with LeaderWorkerSet and DisaggregatedSet

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes with placeholder containers on kind. Real multi-node models need paid GPU nodes; see docs/m1-free-path.md. Namespace: `lws-lab`.

## Why

Models too big for one node (DeepSeek-R1 671B, Llama 3.1 405B in the GKE and vLLM guides) run as a group of pods: a leader and workers holding one sharded copy. Lab and inference ads ask how you run, scale and keep those groups available.

## Steps

1. **Do the maths.** `python3 group_sim.py --serving 4 --size 8 --mtbf-days 30 --restart-min 10 --target 0.999`. A group is down when any member fails, so bigger groups are down more; add spare groups.
2. **Install.** `LWS_VERSION=v1.0.0 ./install.sh`.
3. **Run groups.** `kubectl apply -f lws.yaml`: 2 replicas, each a leader plus a worker, restarted as a group.
4. **Break a worker.** `./verify.sh` deletes one worker and checks the whole group was recreated and the other group was not touched.
5. **Split roles.** Read `disaggregatedset.yaml`: prefill and decode as separate roles that scale on their own. `DS=1 tests/e2e.sh` tries it (fields not checked).
6. **Explain it.** Acceptance item 4 out loud.

## Cloud Foundation tie-back

Same as sizing a multi-AZ service in a landing zone: if any part of a unit failing takes the unit down, run spare units rather than bigger ones, and spread them so one failure domain cannot take more than one.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- LWS v1.0.0 docs overview (lws.sigs.k8s.io, opened in sweep 55): what LWS and DisaggregatedSet are, their concepts, and co-design with llm-d.
- vLLM and GKE multi-host serving guides, DisaggregatedSet KEP 766 (snippets, sweep 39).
- LWS and DisaggregatedSet field names, labels, the release URL and controller names: from memory, not checked.
