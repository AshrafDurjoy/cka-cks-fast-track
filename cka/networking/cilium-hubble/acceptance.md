# Acceptance and test map: B74 Cilium and Hubble policy debugging

Status: unit, integration and performance run on the build laptop. Functional and end to end need the M1 (kind cluster `cilium`, Cilium pinned).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Flow parsing, grouping, explanations (13); kind config, policies, install guard (8) | `python3 cka/networking/cilium-hubble/tests/test_hubble_explain.py`, `test_manifests.py` | Build laptop | Pass |
| Integration | Fixture Hubble export through the command line, YAML parse, install guard | `cka/networking/cilium-hubble/tests/integration.sh` | Build laptop | Pass |
| Functional | Break DNS, read drops from Hubble, fix, verify | `cka/networking/cilium-hubble/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Create cluster, install Cilium, integration, functional, delete cluster | `cka/networking/cilium-hubble/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 50,000 flows explained in under 1 s (fake data) | `test_hubble_explain.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a client pod under an egress policy that lists only the web pod | the client runs `wget http://web` | it fails, and you can say it is DNS, not the web pod | `setup.sh`, then `verify.sh` fails |
| 2 | Hubble running | you run `hubble observe --verdict DROPPED -o json` through `hubble_explain.py` | it reports the UDP/53 egress drop and names the missing DNS rule | `tests/integration.sh` (fixture), `tests/functional.sh` (live) |
| 3 | the fixed policy | you apply it | the client reaches `web` and the policy is still there | `solution.sh`, `verify.sh` |
| 4 | an interviewer asks "a policy looks right but traffic is blocked, why?" | you answer in 2 minutes | once a policy selects a pod for a direction, that direction is default deny; rules add up; the missing rule is often DNS; confirm with Hubble verdicts | spoken |

Not checked: the Hubble JSON field names, the Helm value names, and whether the `hubble` binary is inside the agent pod. The Cilium docs pages opened returned only navigation.
