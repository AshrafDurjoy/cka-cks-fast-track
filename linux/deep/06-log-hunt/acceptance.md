# Acceptance and test map: B68 live log hunt

Status: every level except acceptance runs on the build laptop (no cluster).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Generator (files, seeds, signatures, 5xx rise, one decoy) and grader (9) | `python3 linux/deep/06-log-hunt/tests/test_loghunt.py` | Build laptop | Pass |
| Integration | 18 scenarios (6 causes x 3 seeds) generated, solved by `solve.sh`, graded | `linux/deep/06-log-hunt/tests/integration.sh` | Build laptop | Pass |
| Functional | The scripted answer key finds the right cause and first time for every cause | same script | Build laptop | Pass |
| End to end | Card, solve, grade; a wrong cause is rejected | `linux/deep/06-log-hunt/tests/e2e.sh` | Build laptop | Pass |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 200,000 log lines generated under 2 s (measured 1.1 s) | `test_loghunt.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a fresh seed | you hunt without `answers.md` | `grade.py` passes within 20 minutes | `./hunt.sh` then `grade.py` |
| 2 | the decoy line | you see it first | you say why it is not the cause (once, long before the 5xx jump) | spoken |
| 3 | five hunts on five days | you time them | the last is under 10 minutes | your notes |
| 4 | an interviewer watching | you talk through it | impact window, signature scan, first occurrence, check against impact, first fix | spoken |
