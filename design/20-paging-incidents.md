# Design 20: a paging and incident response system

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- Route alerts from Prometheus, CloudWatch and security tools to the right on-call person within 1 minute.
- Deduplicate, group and escalate; track incidents from page to postmortem; the paging system must work when everything else is down.
- Out of scope: writing the alerts themselves (`observability/`).

## Numbers

| Item | Working |
| --- | --- |
| Alert events | 50,000 a day, mostly duplicates and non-paging |
| Pages | target under 2 per on-call shift per team (a sustainable on-call goal, assumed) |
| Teams | 40 rotations |
| Delivery target | page sent within 60 s of the alert firing |

## Design

- Alertmanager per cluster groups and deduplicates by labels (`team`, `service`, `severity`), with inhibition (a node down hides its pods' alerts).
- A central router receives webhooks, maps `team` to a rotation, and sends pages through two independent channels (a paging vendor plus SMS or phone fallback).
- Escalation: no acknowledgement in 5 minutes goes to the secondary, then the manager.
- Incident record created on page: timeline, commander, status updates; links to the runbook named in the alert annotation.
- Postmortem template (`observability/` incident template), action items tracked to closure.
- Dead man's switch: an always-firing alert must arrive every minute; if it stops, the pipeline itself is broken and pages through the fallback.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Alert storm | Hundreds of pages, people ignore them | Grouping, inhibition, rate limits per rotation |
| Paging vendor down | No pages | Second channel, dead man's switch |
| Wrong routing label | Page goes to nobody | Default route to a platform rotation, test routes in CI |
| Alert fatigue | Real pages missed | Review pages weekly, delete or fix noisy alerts, SLO-based alerting |

## Trade-offs

Page on symptoms (SLO burn) versus causes (fewer, more useful pages, slower to pinpoint); central router (consistent) versus per-team config (flexible, drifts); buy a paging service versus build.

## Spoken-review checklist

- [ ] Grouping, deduplication and inhibition
- [ ] Two delivery paths and a dead man's switch
- [ ] Escalation timers
- [ ] How noise is reduced over time

## Free on the M1

Alertmanager in kind with `tools/python` alert sink as the receiver (`observability/01-alert-fire-and-fix`).

## Sources

- Prometheus Alertmanager docs (grouping, inhibition), Google SRE book chapters on alerting and on-call: not opened this cycle, not checked.
