# Design 10: a multi-region active-active API

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- A customer-facing API in London and Frankfurt, both serving traffic; 99.95% availability.
- Losing one region must not lose acknowledged writes for payments; profile data may lag a few seconds.
- Out of scope: the frontend.

## Numbers

| Item | Working |
| --- | --- |
| Budget | 99.95% allows about 22 minutes of downtime a month |
| Traffic | 20,000 requests per second, 10% writes |
| Inter-region latency (assumed) | about 15 ms round trip London to Frankfurt |
| Synchronous write cost | at least one round trip, so payments get +15 ms |

## Design

- Global routing: DNS latency routing with health checks (Route 53) or a global load balancer; low TTL.
- Stateless API tier in both regions on Kubernetes, same image digest, same GitOps config.
- Data by class: payments in a store with synchronous cross-region commit (Aurora DSQL, Spanner-style, or a consensus store; product choice not checked); profiles in a multi-region replicated store with last-writer-wins and conflict logging.
- Idempotency keys on every write so client retries during failover do not double-charge.
- Regular failover game days; capacity in each region to take 100% of traffic.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Region down | Half the clients fail until DNS moves | Health-checked routing, short TTL, clients retry |
| Network split between regions | Writes conflict | Payments refuse writes without quorum; profiles accept and reconcile |
| Capacity shortfall on failover | Second region overloads | Run each at under 50%, or autoscale with warm buffers |
| Bad deploy in both regions | Global outage | Deploy one region first, bake, then the other |

## Trade-offs

CAP in practice: consistency for money, availability for profiles; active-active (no idle region, harder data) versus active-passive (simpler, slower failover, wasted capacity).

## Spoken-review checklist

- [ ] Split data by consistency need
- [ ] Gave the latency cost of synchronous writes
- [ ] Idempotency for retries
- [ ] Region-by-region deploys

## Sources

- AWS Route 53 routing policy docs, AWS Well-Architected reliability pillar: not opened this cycle, not checked.
