# Acceptance and test map: B73 incident evidence capture

Status: unit, integration and performance run on the build laptop. Functional and end to end need the M1 (kind cluster `cka`).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Capture plan, read-only rules, secrets refused, bad names refused (12); postmortem draft, integrity check (12) | `python3 observability/incident-evidence/tests/test_capture.py`, `test_postmortem.py` | Build laptop | Pass |
| Integration | Real `capture.py` against a fake `kubectl` on PATH, then the draft, a tamper check, a refused namespace | `observability/incident-evidence/tests/integration.sh` | Build laptop | Pass |
| Functional | Break scenario 05, capture, draft names service `api`, fix, capture, draft clean | `observability/incident-evidence/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster check, integration, functional | `observability/incident-evidence/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 200 restarted pods captured in under 2 s; 5,000 pods and events parsed in under 1 s (fake data) | `test_capture.py`, `test_postmortem.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a namespace with a crashing pod | you run `capture.py` | events, pod state, describe and previous logs are on disk with a checksum each, and no Secret was read | `tests/integration.sh` |
| 2 | the evidence folder | you run `postmortem.py` | the draft lists the bad pod, services with no ready endpoints and warning events, and leaves the root cause blank | `test_postmortem.py` |
| 3 | someone edits a captured file | you run `postmortem.py` again | the draft says CHANGED SINCE CAPTURE | `tests/integration.sh` |
| 4 | a manager asks "why did you not write the cause?" | you answer in 1 minute | evidence is not a verdict; each cause is a hypothesis with a check that would confirm it | spoken |
| 5 | an interviewer asks "what do you do in the first hour of an incident?" | you answer in 3 minutes | copy the evidence before it expires (events last about an hour, a restart overwrites the last logs), then diagnose | spoken |

Not checked: the one-hour event lifetime and the log overwrite are from a search snippet. The `kubectl get -o wide` column layouts are from memory.
