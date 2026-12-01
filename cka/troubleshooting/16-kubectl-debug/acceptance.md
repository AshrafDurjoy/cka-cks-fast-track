# Acceptance and test map: kubectl debug lab (B86)

Status: the offline levels ran on the build laptop. The functional and end to end levels need the M1 (kind cluster `cka`). Whether the pause image really has no shell and whether `crashy` crashes as described were not run.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | YAML in the scripts, names, mount paths, image pins, kubectl flags and help text (11) | `python3 cka/troubleshooting/16-kubectl-debug/tests/test_lab.py` | Build laptop | Pass |
| Integration | The unit checks, syntax, executable bits, shellcheck, script agreement | `cka/troubleshooting/16-kubectl-debug/tests/integration.sh` | Build laptop | Pass |
| Functional | setup, verify fails, solution, verify passes, and a copied IP without an ephemeral container is refused | `cka/troubleshooting/16-kubectl-debug/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster check, integration, functional | `cka/troubleshooting/16-kubectl-debug/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | Not applicable: the lesson is a short manual exercise | | | |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a pod whose image has no shell | you run `kubectl exec ... -- sh` | it fails, and you know the next move is `kubectl debug` | `setup.sh`, then exec |
| 2 | the same pod | you add an ephemeral container with `--target` | you can read its IP from inside and the pod is not restarted | `verify.sh` |
| 3 | a pod in CrashLoopBackOff | you read `--previous` logs and a command-replaced copy | you find the wrong mount path without touching the original | `verify.sh` after the fix |
| 4 | an interviewer asks "the image has no shell and the pod is crashing, how do you debug it?" | you answer in 3 minutes | ephemeral container for a running pod, a copy with a changed command for a crashing one, node debugging for node problems, least privilege profile, clean up | spoken |

Not checked: the pause image having no shell, the target container sharing its process namespace on the kind runtime, ephemeral containers staying until pod deletion, and the backoff timing (snippets).
