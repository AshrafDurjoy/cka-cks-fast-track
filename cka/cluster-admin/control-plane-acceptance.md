# Acceptance and test map: B59 control plane at scale

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | APF objects and noisy client (3); Go backoff (6) | `python3 cka/cluster-admin/tests/test_apf.py`; `cd tools/go/backoff && go test ./...` | Build laptop | Pass |
| Integration | shellcheck, both suites, gofmt and vet, notes markers | `cka/cluster-admin/tests/b59_integration.sh` | Build laptop | Pass |
| Functional | The noisy SA is classified into noisy-low and /readyz stays under 2 s | `cka/cluster-admin/09-api-priority-fairness/verify.sh` | M1 (kind) | Not run |
| End to end | reset, setup, verify fails, solution, verify passes, reset | `scripts/run-scenario.sh cka/cluster-admin/09-api-priority-fairness` | M1 (kind) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 retry decisions under 1 s; /readyz under 2 s while noisy runs | `TestPerformanceTenThousandDecisions`; `verify.sh` | Build laptop; M1 | Pass; not run |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a client flooding LIST calls | you apply a FlowSchema and a small priority level | its requests queue in their own lane and system traffic is fine | `verify.sh` |
| 2 | the API answers 429 with Retry-After 0 twice | the Go client calls | it waits and succeeds on the third call; 403 is never retried | `go test ./...` |
| 3 | etcd p99 commit latency rising | you diagnose | you name disk fsync, DB size and defrag, object counts, leader changes, and bad LIST clients | `docs/etcd-performance.md`, spoken |
| 4 | an interviewer asks "the API server is slow at 3,000 nodes" | you answer in 5 minutes | APF metrics and noisy flows, etcd disk and size, LIST vs watch, client backoff, when to split into more clusters | spoken |
