# Design 15: a batch job queue

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- Teams submit jobs (data processing, evaluation runs) by API; jobs run on Kubernetes.
- At-least-once execution, priorities, per-team limits, retries with backoff, status visible to users.
- Out of scope: GPU gang scheduling (design 04).

## Numbers

| Item | Working |
| --- | --- |
| Submissions | 1 million jobs a day, about 12 per second, 100 per second at peak |
| Running at once | average job 5 minutes, so 12 x 300 = about 3,600 concurrent |
| State | 1 KB per job record, 1 GB a day, keep 30 days hot |

## Design

- API writes the job to a database (Postgres) with state `queued`; the database is the source of truth.
- Dispatchers claim jobs with `SELECT ... FOR UPDATE SKIP LOCKED` in priority order, respecting per-team running limits.
- Each job runs as a Kubernetes Job (or through Kueue for quotas); a lease with a heartbeat marks it running.
- A reaper requeues jobs whose lease expired (worker died), up to max attempts; then `failed` with the reason.
- Idempotency: jobs carry an id; workers write outputs to a path keyed by job id, so a rerun overwrites, never duplicates.
- Events to users by webhook or a status endpoint.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Dispatcher crash | Claimed jobs stuck | Leases expire, reaper requeues |
| Poison job | Retries forever | Max attempts, dead-letter state |
| One team floods | Others wait | Per-team concurrency limits, fair ordering |
| Database overload | Everything stops | Index on (state, priority), archive old rows, read replicas for status |

## Trade-offs

Database queue (simple, transactional, enough at this rate) versus a broker like SQS or Kafka (scale, less querying); exactly-once is not on offer, so design for idempotent jobs.

## Spoken-review checklist

- [ ] Concurrency maths
- [ ] Claim, lease and reaper explained
- [ ] Idempotency of outputs
- [ ] Fairness between teams

## Free on the M1

Postgres and a Python dispatcher in kind; Kueue for limits (`gpu/kueue`).

## Sources

- PostgreSQL docs on `SKIP LOCKED`, Kubernetes Job docs (backoffLimit, TTL): not opened this cycle, not checked.
