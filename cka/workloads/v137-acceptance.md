# Acceptance and test map: B50 Kubernetes v1.37 labs (07, 08, 09)

Status: not run on a cluster. Ashraf ticks each line on the M1 with kind v1.37.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Scripts, namespaces and key YAML fields of the three labs | `python3 cka/workloads/tests/test_v137_labs.py` | Build laptop | Pass (6) |
| Integration | The pieces each lab relies on answer: Workload API served, external metric `queue_depth` from prometheus-adapter, resize subresource accepted | `kubectl api-resources --api-group=scheduling.k8s.io`; `kubectl get --raw /apis/external.metrics.k8s.io/v1beta1/namespaces/cka-wl-08/queue_depth`; `kubectl patch ... --subresource resize --dry-run=server` | M1 | Not run |
| Functional | Each lab: verify fails before the solution and passes after | `scripts/run-scenario.sh cka/workloads/07-gang-scheduling-workload-api` (and 08, 09) | M1, CI | Not run |
| End to end | All workload labs in one go | `scripts/run-scenario.sh --all cka/workloads` | M1, CI | Not run |
| Performance | HPA cold start: from `DEPTH=12` to first worker Ready under 60 s; resize applied under 10 s | Time it in lab 08 "Break it" step 3 and lab 09 verify | M1 | Not measured |

| # | Given | When | Then | Done |
| --- | --- | --- | --- | --- |
| 1 | 3 training pods needing 4 GPUs each, room for 2 | the gang Workload is applied | none of them binds until all can | |
| 2 | a worker with an empty queue | the HPA uses `queue_depth` with `minReplicas: 0` | replicas reach 0 and the HPA shows `ScaledToZero=True`; a non-empty queue brings them back | |
| 3 | a throttled native sidecar | it is resized through `--subresource resize` | the kubelet reports 200m, same pod UID, restart count 0 | |
| 4 | the Workload API field names | checked with `kubectl explain` on v1.37 | `solution.sh` in lab 07 is corrected if they differ, and its "not checked" note removed | |
