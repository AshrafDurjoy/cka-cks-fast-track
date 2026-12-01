# Acceptance and test map: B69 Kubeflow Trainer

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Quota fit, deadlock rule, gang note, units, lab files (8) | `python3 ai-infra/kubeflow-trainer/tests/test_trainjob.py` | Build laptop | Pass |
| Integration | Checker CLI with and without the queue label, YAML, install guard | `ai-infra/kubeflow-trainer/tests/integration.sh` | Build laptop | Pass |
| Functional | Too little quota: held as a whole, no pods; enough quota: TrainJob completes | `ai-infra/kubeflow-trainer/verify.sh` | M1 (kind) | Not run |
| End to end | Install Trainer and Kueue, quota, queues, code, verify | `TRAINER_VERSION=<pinned> KUEUE_VERSION=<pinned> ai-infra/kubeflow-trainer/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 checks under 1 s | `test_trainjob.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a job whose workers fit the quota but not with its data initializer | you check it before submitting | deadlock risk without gang admission, a note with it | `check_trainjob.py` |
| 2 | the same job queued in Kueue | quota is short | nothing starts; once quota is raised it completes | `verify.sh` |
| 3 | a 2-node CPU TrainJob | it runs | each rank trains on half the data with the gloo backend | TrainJob logs |
| 4 | an interviewer asks "our 64-GPU job hangs at start every Monday" | you answer in 3 minutes | partial admission and the initializer deadlock, gang admission (Kueue, workload-aware scheduling), size quotas for the whole job | spoken |
