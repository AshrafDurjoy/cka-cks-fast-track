# Design 18: service discovery and DNS at scale

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- 20 clusters and 200 cloud accounts; services must find each other across clusters and on-premises by name.
- Name changes visible within 30 seconds; DNS must never be the reason for an outage.
- Out of scope: public DNS for customers.

## Numbers

| Item | Working |
| --- | --- |
| Pods | 20 clusters x 2,500 pods = 50,000 pods |
| Lookups (assumed 20 per pod per second without caching) | 1 million queries per second |
| With node-local caching (assumed 90% hit rate) | 100,000 per second reach CoreDNS |
| `ndots:5` effect | An external name can cost up to 5 extra lookups through search domains |

## Design

- In cluster: CoreDNS with NodeLocal DNSCache on every node, autoscaled on cluster size.
- Cross-cluster: multi-cluster Services (MCS API) or a service mesh catalog; names like `svc.clusterset.local` (support not checked per provider).
- Cloud and on-premises: Route 53 private hosted zones shared through Resolver rules; forwarding rules for the on-premises domain, and inbound endpoints for on-premises to resolve cloud names.
- Client hygiene: `ndots:2` or fully qualified names for external calls, connection reuse, sensible TTLs.
- Monitoring: query rate, SERVFAIL and NXDOMAIN rates, latency per resolver.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| CoreDNS overloaded | Timeouts everywhere | Node-local cache, autoscale, alert on latency |
| conntrack races on UDP | 5-second lookup delays | Node-local cache over TCP upstream (known kernel issue, not checked) |
| Resolver rule misconfigured | Whole account cannot resolve on-premises | Rules as code, tests, staged rollout |
| Stale records after failover | Traffic to a dead endpoint | Short TTLs on failover records, health-checked records |

## Trade-offs

DNS (universal, caches make it slow to change) versus a service mesh registry (fast updates, more moving parts); one shared resolver hub (central control) versus per-account rules.

## Spoken-review checklist

- [ ] Query rate maths and caching
- [ ] `ndots` and search domains explained
- [ ] Hybrid cloud and on-premises path
- [ ] DNS failure signals

## Cloud Foundation tie-back

Route 53 Resolver endpoints and rules shared through RAM across a landing zone are this design's hybrid layer.

## Sources

- Kubernetes docs "DNS for Services and Pods" and "Using NodeLocal DNSCache", Route 53 Resolver docs: not opened this cycle, not checked. Lab: `cka/networking/11-coredns-stub-domain`.
