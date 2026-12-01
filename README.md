# CKA + CKS Fast Track

Top-down, 80/20 plan for the CKA and then the CKS exam.

## Goal

Pass the CKA and CKS, and use them to learn and build AI / LLM infra on Kubernetes.
Passing is the checkpoint. The build is the point. See `docs/ai-infra-track.md`. What to learn first is ranked by UK job ads in `docs/ad-count-2026-12.md`. The current goal, plan and employers are in `GOAL.md`, `docs/roadmap.md`, `docs/30-day-plan.md` and `docs/employers.md`.

## Method (top-down)

1. See a working fix first. Run it.
2. Then explain every field and command. Why it works.
3. Break it on purpose. Fix it again, timed.
4. Repeat until the speed is exam speed.

## Pareto: where the marks are

CKA (2 hours, pass 66%)

| Domain | Weight | Priority |
| --- | --- | --- |
| Troubleshooting | 30% | 1 |
| Cluster architecture, install, config | 25% | 2 |
| Services and networking | 20% | 3 |
| Workloads and scheduling | 15% | 4 |
| Storage | 10% | 5 |

CKS (2 hours, pass 67%, needs a valid CKA)

| Domain | Weight |
| --- | --- |
| Minimize microservice vulnerabilities | 20% |
| Supply chain security | 20% |
| Monitoring, logging, runtime security | 20% |
| Cluster hardening | 15% |
| System hardening | 15% |
| Cluster setup | 10% |

Weights are from memory. Check them against the current CNCF curriculum before you book.

## The 20% that gives 80%

- kubectl speed: aliases, `--dry-run=client -o yaml`, `kubectl explain`.
- vim and YAML editing without thinking.
- Troubleshooting: node NotReady, kubelet, static pods, bad manifests, DNS, services with no endpoints.
- kubeadm: upgrade, etcd backup and restore.
- RBAC, NetworkPolicy, PV/PVC, Ingress, taints, affinity.
- CKS: NetworkPolicy, AppArmor, seccomp, Pod Security, Trivy, Falco, audit logs, kube-bench.

## Plan

| Week | Focus |
| --- | --- |
| 1 | Setup, kubectl speed, workloads, scheduling |
| 2 | Services, networking, storage |
| 3 | Cluster admin: kubeadm, etcd, RBAC |
| 4 | Troubleshooting drills, timed mock exams |
| 5-6 | CKS: hardening, supply chain, runtime |
| 7 | CKS mock exams, weak spots |

## Layout

- `docs/` method, cheatsheet, tracker
- `cka/` one folder per domain: scenario, solution, explanation
- `cks/` same
- `labs/` local cluster setup
- `ai-infra/` LLM-on-Kubernetes builds, one per stage
- `scripts/`, `Makefile` lab setup and the scenario runner
- `terraform/` EKS lab (sandbox account only)
- `docs/START-HERE.md` begin here on the new Mac

## Local lab

No Docker Desktop. Use Colima and kind.

```bash
brew install colima kind kubectl
colima start --cpu 4 --memory 8
kind create cluster --config labs/kind-config.yaml
```

## CI

`.github/workflows/labs.yml` runs on every pull request and push to main: unit tests (Python, Go, bats, shellcheck), then every scenario on a kind cluster with `scripts/run-scenario.sh --all <folder>`. Each scenario must fail `verify.sh` before its solution and pass after. Scenarios with a `SKIP-CI` file (kubeadm lab, bpftrace, perf) run only on the M1. Run the same thing locally: `scripts/run-scenario.sh --all cka/workloads`.
