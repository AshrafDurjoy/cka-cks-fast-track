# Troubleshooting scenarios (CKA, 30% of the exam)

Status: not run. Layout and rules: `docs/conventions.md`. Each folder is one broken state with `setup.sh`, `verify.sh`, `solution.sh`, `reset.sh` and a README.

```bash
S=cka/troubleshooting/09-readiness-probe
$S/setup.sh       # create the fault
$S/verify.sh      # FAIL now, PASS when you have fixed it
$S/solution.sh    # reference fix (only after your own attempt)
$S/reset.sh       # clean up
make drill S=$S   # timed attempt, logged to docs/timings.csv
bats tests/scenarios.bats                       # offline structure checks
LAB_LIVE=1 SCENARIO_GLOB='cka/troubleshooting/*' bats tests/scenarios.bats   # setup, verify fails, solution, verify passes, reset
```

| # | Fault | Lab | Plan day |
| --- | --- | --- | --- |
| 01 | Node NotReady, kubelet stopped | kubeadm | 8 |
| 02 | kubelet bad config | kubeadm | 8 |
| 03 | Scheduler static pod broken | kubeadm | 8 |
| 04 | kube-apiserver bad flag | kubeadm | 8 |
| 05 | Service with no endpoints, then wrong targetPort | kind | 3 |
| 06 | CrashLoopBackOff from a failing start command | kind | 2 |
| 07 | Release stuck on ImagePullBackOff | kind | 2 |
| 08 | Cluster DNS down (CoreDNS at zero) | kind, touches kube-system | 3 |
| 09 | Rollout stuck on a bad readiness probe | kind | 2 |
| 10 | RBAC: service account forbidden | kind | 11 |
| 11 | Named targetPort that does not exist | kind | 3 |
| 12 | NodePort Service on the wrong protocol | kind | 3 |
| 13 | NetworkPolicy allow rule with a label typo | kind, CNI must enforce policy | 4 |
| 14 | PVC Pending on a missing StorageClass | kind | 6 |
| 15 | Pin a model to the GPU node (label and taint) | kind, touches a node | 6 |
| 16 | kubectl debug: ephemeral container on a pod with no shell, and a CrashLoopBackOff copy | kind | 8 |

Top-down loop for each one:
1. Read the README Solution and Explanation. Run `solution.sh` once and watch it work.
2. `reset.sh`, `setup.sh`, then fix it yourself against a stopwatch. Log the time.
3. A week later, do the README's variant cold.

Scenario 13 needs a network plugin that enforces NetworkPolicy. kind's default plugin may not. If `verify.sh` for 13 passes straight after `setup.sh`, install Calico in the lab first (not checked).
