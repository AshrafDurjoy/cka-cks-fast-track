# Test strategy: six levels for everything built

Status: applies to B43 onward, and to older items when they are touched. Each item records which levels ran where.

## Levels

| Level | Question it answers | Tool in this repo | Where it runs |
| --- | --- | --- | --- |
| 1. Unit | Does each function do the right thing in isolation? | `unittest`, `go test`, `cargo test`, `bats`, `terraform test` with mocks | Build laptop, CI, M1 |
| 2. Integration | Do two real parts work together (code plus a real API server, a real model server, a real database)? | `tests/integration/` scripts against kind, LocalStack, llama.cpp; `go test -tags integration` with envtest | M1, CI (kind) |
| 3. Functional | Does one feature do what its README says, from the outside? | Lesson `verify.sh` (must fail before the fix, pass after) via `scripts/run-scenario.sh` | M1, CI (kind) |
| 4. End to end | Does the whole flow work from start to finish? | `make pN-up`, the flow, `make pN-down`, with a smoke check script | M1, CI for kind-only flows |
| 5. Acceptance | Is the backlog item done as written? | `acceptance.md` per item: Given/When/Then lines, each with the command or check that proves it | Ashraf, on the M1 |
| 6. Performance | Is it fast enough and does it hold under load? | `tools/python/bench.py` or a small load script with stated thresholds (p95 latency, throughput); result table in the README | M1 (numbers only count from real runs) |

## Rules

1. Tests first at levels 1 and 3, as before.
2. Every item ships with: unit tests that run on the build laptop, an integration test script, a functional `verify.sh` or equivalent, an end-to-end smoke script, an `acceptance.md`, and a performance check with a threshold.
3. Thresholds are starting guesses until measured; mark them "not measured" until a real run sets them.
4. Only level 1 can run on the build laptop (no clusters, no installs). The rest are written, syntax-checked and marked "not run" until the M1 or CI runs them.
5. CI (`.github/workflows/labs.yml`) runs levels 1 and 3 now; levels 2 and 4 are added per item where they fit in kind.

## Per-item record

Add this table to each item's README:

| Level | File | Ran where | Result |
| --- | --- | --- | --- |

## Whole-repo check (offline)

`make offline` (or `scripts/offline-regression.sh`) runs every unit suite and every integration script that needs no cluster, and prints one summary. On 2026-12-01 on the work Mac: 107 passed, 0 failed, 5 skipped. The five skipped integration scripts need a kind cluster, the DRA driver, the Lima VMs or a signed image; they are listed with the reason in `scripts/offline-skip.txt`. A skipped script is not a pass. The functional and end to end scripts are never part of this run.

## Finding what is unverified

`scripts/unchecked-claims.sh` counts the phrases "not checked", "from memory" and "not verified" per file (`--total` for one line, a number for the top N). On 2026-12-01 it found 604 lines in 372 files. A high count in a file means read the official source before you trust it. It is a pointer, not a measure of correctness: a file with no such phrase may still be wrong.

## Checking flags against the tools you have

`tools/tests/test_cli_flags.py` holds a table of commands and the flags the repo's scripts and READMEs rely on (kubectl, terraform, helm, kind, docker, shellcheck, etcdctl). It reads each installed tool's own help and fails when a flag is missing; a tool that is not installed is skipped and named. On 2026-12-01 it checked 32 commands on the work Mac (kubectl v1.33.3, Terraform 1.12.2, helm v3.17.3, etcdctl 3.7.3). Rerun it on the personal MacBook after `make bootstrap`: newer kubectl and Terraform versions are where a wrong flag would show up. It proves a flag exists, not that it does what a README says.
