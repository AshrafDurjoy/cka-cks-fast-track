# Design 11: an audit log pipeline for a regulated firm

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- Collect audit events from 200 cloud accounts, 20 Kubernetes clusters and the AI gateway (who called which model with which data class).
- Tamper-evident, kept 7 years, searchable for 90 days, with alerts on risky events within 5 minutes.
- Out of scope: application debug logs (design 03).

## Numbers

| Item | Working |
| --- | --- |
| Events | 5,000 per second average, 20,000 at peak |
| Size | 1 KB each: 5 MB/s, about 430 GB a day raw |
| 7 years compressed (assumed 10x) | 430 GB x 365 x 7 / 10, about 110 TB |
| Hot search, 90 days | about 39 TB raw, so index only key fields |

## Design

- Sources: CloudTrail organisation trail, Kubernetes API audit logs (`cks/_lab/audit-policy.yaml` levels), gateway events.
- Transport: a buffered stream (Kinesis or Kafka) so spikes do not drop events; producers retry.
- Archive: write-once object storage (S3 Object Lock in compliance mode) in a separate log-archive account; hash chains or digest files for tamper evidence.
- Search: a 90-day index of selected fields (OpenSearch or a SIEM).
- Detection: stream rules (root login, secret read by an unknown identity, policy change, model call with restricted data) page within 5 minutes.
- Access: read-only for auditors, break-glass logged.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Stream backlog | Detection delay | Alert on consumer lag, scale consumers |
| Source stops sending | Silent gap | Heartbeat check per source: no events in 15 minutes pages |
| Attacker in a workload account | Tries to delete logs | Archive in another account, Object Lock, SCP denies trail changes |
| Index cost growth | Budget overrun | Field allow-list, tiered storage |

## Trade-offs

Index everything (fast answers, high cost) versus archive plus query on demand (Athena, cheap, slow); build a SIEM pipeline versus buy one.

## Spoken-review checklist

- [ ] Storage maths for 7 years
- [ ] Tamper evidence and account separation
- [ ] Gap detection per source
- [ ] Detection latency target met

## Cloud Foundation tie-back

This is a landing zone log-archive account plus security tooling account, extended with Kubernetes and AI gateway events.

## Sources

- AWS CloudTrail organisation trail docs, S3 Object Lock docs, Kubernetes auditing docs: not opened this cycle, not checked.
