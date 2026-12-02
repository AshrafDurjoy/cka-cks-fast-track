# jobapi: one job API over Kubernetes, Kueue and Slurm (backlog B46)

Lab: kind-cka on the M1 (Kueue from `gpu/kueue`), plus the Slurm lab in `ai-infra/slurm`. Free.
Status: unit and performance tests pass on the build laptop (`go test`); integration, functional and end-to-end tests are not run.

## Scenario

A neocloud ad asks for "a platform API that abstracts multiple backends behind one interface" (Together AI, snippet in `docs/sweep-log.md`). Research teams use Slurm, platform teams use Kubernetes with Kueue, and users should not need to know which. Build one API: one job spec, one set of phases, team isolation, and adapters per backend.

## Solution

```bash
cd tools/go/jobapi && go test ./...                 # validation, routing, phases, isolation, adapters, perf
go run ./cmd/jobapi --listen 127.0.0.1:8090 --namespace jobs &
curl -s -H 'X-Team: team-a' -d '{"name":"hello","image":"busybox:1.36.1","command":["echo","hi"]}' localhost:8090/jobs
curl -s -H 'X-Team: team-a' localhost:8090/jobs/jobs/hello        # {"phase":"Succeeded",...}
tests/integration.sh && tests/functional.sh                       # on kind with Kueue
```

## Explanation

| Part | Job |
| --- | --- |
| `JobSpec.Validate` | Rejects bad names, unpinned or `:latest` images, more than 64 GPUs, unknown backends, before any backend is called |
| `Backend` interface | `Submit`, `NativeStatus`, `MapPhase`: the whole contract an adapter must meet |
| One `Phase` vocabulary | Kubernetes conditions (Complete, BackoffLimitExceeded) and Slurm states (COMPLETED, TIMEOUT) map to Pending, Running, Succeeded, Failed |
| `KubernetesBackend` | Writes a `batch/v1` Job; with a queue it is suspended and labelled so Kueue admits it against quota |
| `SlurmBackend` | Writes an `sbatch` script with partition, account (team) and GPUs; every argument single-quoted |
| Injected runner | Tests swap `kubectl` and `sbatch` for a fake, so adapters are tested without a cluster |
| Team isolation | A job id from another team returns 404, so ids leak nothing |

Design notes for an interview: version the API (`/v1/jobs`) before others depend on it; keep the spec small and add backend-specific options under one `extensions` field; store jobs in a database instead of memory so a restart loses nothing; take the team from a verified token, not a header.

Slurm backend: point `sbatch` and `sacct` at the lab by putting small wrappers on PATH that run `docker compose -f ai-infra/slurm/compose.yaml exec -T slurmctld sbatch` (not automated here).

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `server_test.go`, `adapters_test.go` | Build laptop | Pass |
| Integration | `tests/integration.sh` (binary plus real API server) | M1 (kind) | Not run |
| Functional | `tests/functional.sh` (Kueue admission path) | M1 (kind plus Kueue) | Not run |
| End to end | `tests/e2e.sh` | M1 | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `TestThousandSubmitsUnderOneSecond` | Build laptop | Pass |

## Break it and redo

1. Add a `RayJob` backend: write the adapter and its tests first, reuse `ai-infra/ray/rayjob.yaml` as the template.
2. Make `GET /jobs` list a team's jobs with paging.
3. Replace the in-memory map with SQLite and prove a restart keeps job ids.

## Cloud Foundation tie-back

Account vending works the same way: one request format for teams, one status they understand, and adapters to whatever actually creates the account. The interface is the product; the backends can change behind it.

## Sources

- Kubernetes Job API docs (conditions, suspend), Kueue docs (queue-name label), Slurm `sbatch` and `sacct` man pages, Go `net/http` and `httptest` docs: not opened this cycle, not checked.
