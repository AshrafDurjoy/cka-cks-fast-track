# Project 3: Kubernetes incident playbook

Status: not run. The scenarios already exist in `cka/troubleshooting/` (15) and `cka/networking/` (11); this page packages them as an incident playbook with timed fixes.

## What it proves

You can find and fix real failures quickly: nodes NotReady, broken control-plane components, DNS, Services with no endpoints, crash loops, image pulls, probes, RBAC, NetworkPolicy, storage, GPU node pinning. Each one is reproducible, and CI proves the fix works (`scripts/run-scenario.sh`).

## Diagram

```
 setup.sh (breaks something) --> you: symptoms -> hypothesis -> evidence -> fix -> verify.sh
                                          |
                     timings recorded in docs/timings.csv --> make report (progress table)
 CI: reset -> setup -> verify must FAIL -> solution -> verify must PASS -> reset
```

## Run it

| Command | Does | Free? |
| --- | --- | --- |
| `make p3-up` | kind cluster, then every troubleshooting scenario end to end (self-check) | Yes |
| `make drill S=cka/troubleshooting/08-dns-down` | Timed drill on one scenario | Yes |
| `make report` | Table of your times per scenario | Yes |
| `make p3-down` | Delete the cluster | Yes |

## Numbers (fill from real runs)

| Measure | Value |
| --- | --- |
| Scenarios | 26 (15 troubleshooting, 11 networking) |
| Passing in CI | |
| Median time to fix, first attempt | |
| Median time to fix, cold a week later | |
| Slowest scenario and why | |

## Failure write-up

Pick the scenario you were slowest on. Write the incident as if it happened in production: timeline, signals, what you checked first and why that was wrong, the fix, and what alert or runbook would have cut the time.

## Built from

`cka/troubleshooting/`, `cka/networking/`, `scripts/run-scenario.sh`, `.github/workflows/labs.yml`, `observability/runbooks/`.
