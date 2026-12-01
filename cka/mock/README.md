# CKA mock exams

Status: not run. Plan days 12, 13 and 15. Roadmap M07.

| Mock | What | When |
| --- | --- | --- |
| Simulator attempt 1 | Included with the exam purchase (verified 2026-12-01) | Day 12 |
| Simulator attempt 2 | Same | Day 13 |
| `mock-a.tsv` | Own mock: 17 tasks from this repo, 100 points, weights match the exam, kind only | Day 15, or earlier as a dry run |

Mock A domain points (from the exam weights): troubleshooting 30, cluster-admin 25, networking 20, workloads 15, storage 10. `python3 -m tools.python.mock check cka/mock/mock-a.tsv` proves the file still matches.

## Run it

```bash
make lab-up                     # kind cluster, plus Calico if NetworkPolicy is not enforced
cka/mock/run.sh                 # sets up all tasks, starts a 2-hour clock, then verifies and scores
cka/mock/run.sh cka/mock/mock-a.tsv --pass-mark <N>   # N from the Candidate Handbook (not checked)
cka/mock/reset-all.sh           # clean up afterwards
```

Rules that make it a fair test:
1. Read only the **Scenario** section of each task README. Close the rest.
2. Official docs only (kubernetes.io), the way the exam allows. No notes, no search engine.
3. Use the exam aliases from `docs/cheatsheet.md`, nothing else.
4. Write the score, the time used and every missed task in `docs/tracker.md`.

## Known limits

- Every task is set up at the start, so tasks share the cluster at once, like the real exam. Troubleshooting 08 (CoreDNS at zero) and 15 (node taint) are left out because they would break or skew other tasks.
- The kubeadm tasks (etcd, upgrades, certificates) are not in Mock A. Drill them separately, timed, on the kubeadm lab.
- `verify.sh` checks the result, not the method. On the real exam, partial credit may exist per task (not checked); here a task is all or nothing.
- You have seen these scenarios before. Mock A tests speed and recall, not novelty. The simulator attempts cover novelty.

## Gate

The 30-day plan's gate for sitting the exam: the last two mocks at least 15 points over the pass mark.

## Sources

- Linux Foundation CKA page (exam domains, simulator attempts): opened 2026-12-01, see `docs/30-day-plan.md` exam facts. Candidate Handbook (pass mark): not opened, not checked.
