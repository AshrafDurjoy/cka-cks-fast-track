# Acceptance and test map: B62 Kueue topology and multi-cluster

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Placement checker and TAS manifests (8) | `python3 ai-infra/kueue-tas/tests/test_tas.py` | Build laptop | Pass |
| Integration | CLI fixtures, MultiKueue YAML, install guard | `ai-infra/kueue-tas/tests/integration.sh` | Build laptop | Pass |
| Functional | rack-required pods share a rack on real kind nodes | `ai-infra/kueue-tas/verify.sh` | M1 (kind) | Not run |
| End to end | Cluster, Kueue, TAS objects, Jobs, verify; MULTIKUEUE=1 dispatches to a second cluster | `KUEUE_VERSION=<pinned> ai-infra/kueue-tas/tests/e2e.sh` | M1 (kind, about 8 GB) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 20 checks of a 10,000-pod job under 1 s | `test_tas.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | 4 workers in 2 blocks and 4 racks | a 3-pod Job requires one rack | all 3 pods land in one rack | `verify.sh` |
| 2 | a 4-pod Job that prefers one block | there is room | it shares a block; if not, it spreads and the checker only notes it | `verify.sh` |
| 3 | a manager and a worker cluster | a Job is queued on the manager | it runs on the worker | `MULTIKUEUE=1 tests/e2e.sh` |
| 4 | an interviewer asks "why is my 512-GPU job slow on a quiet cluster?" | you answer in 4 minutes | placement across blocks and racks, TAS required vs preferred, link to the all-reduce model (B55), multi-cluster when one cluster is full | spoken |
