# Acceptance and test map: B78 container memory accounting

Status: unit, integration and performance run on the build laptop. Functional and end to end need the M1 (kind cluster `cka`, cgroup v2). Nothing here was run on a real container.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Reading, working set, headroom, explanations, trend (18) | `python3 linux/deep/07-memory-accounting/tests/test_memstat.py` | Build laptop | Pass |
| Integration | Command line on three fixture groups, trend, refusal, lab scripts agree with the explainer | `linux/deep/07-memory-accounting/tests/integration.sh` | Build laptop | Pass |
| Functional | Grower OOM killed, filler read as cache heavy, fix, verify | `linux/deep/07-memory-accounting/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster check, integration, functional | `linux/deep/07-memory-accounting/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 2,000 groups explained in under 1 s (fixture files) | `test_memstat.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a group at 94% of its limit, mostly page cache | you run `memstat.py` | it says not a leak and not an OOM risk by itself | `python3 linux/deep/07-memory-accounting/memstat.py linux/deep/07-memory-accounting/fake/cache-heavy` |
| 2 | a group with working set at 97% of the limit and one OOM kill | you run `memstat.py` | it says close to the limit and reports the kill | `... fake/leak` |
| 3 | a group over `memory.high` 37 times | you run `memstat.py` | it says processes are slowed, latency not restarts | `... fake/throttled` |
| 4 | an interviewer asks "memory looks free but the pod was OOMKilled, why?" | you answer in 3 minutes | the limit is on the cgroup, not the node; the working set counts what cannot be reclaimed; `free` and `kubectl top` count different things | spoken |
| 5 | an interviewer asks "RSS or working set for an alert?" | you answer in 2 minutes | working set for OOM risk, RSS (anon) for leak hunting, with the reasons | spoken |

Not checked: the working-set formula and the meaning of the `memory.events` keys (course working model from search snippets), that a pod sees its own cgroup at `/sys/fs/cgroup`, and whether the 60 MB shell variable really exceeds 64Mi in busybox (the functional script says so if it does not).
