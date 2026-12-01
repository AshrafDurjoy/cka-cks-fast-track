# Conventions

Every author (human or agent) follows these rules. They make the repo runnable from one laptop with no hidden steps.

## Status labels

Every command block, script and number carries one of these labels.

| Label | Meaning |
| --- | --- |
| `not run` | Written, never executed. Default for everything until you run it. |
| `run YYYY-MM-DD` | You ran it and it did what the README says. |
| `snippet only` | A figure from a search result, blog or paper you have not opened. |
| `verified YYYY-MM-DD <source>` | You opened the primary source and checked it. |

When you run something, change `not run` to `run YYYY-MM-DD` in the same commit.

## Lab contract

| Item | Value |
| --- | --- |
| Container runtime | Colima (no Docker Desktop) |
| CKA/general cluster | kind, name `cka`, context `kind-cka`, 1 control plane + 2 workers |
| CKS cluster | kind, name `cks`, context `kind-cks`, audit log + admission config enabled (see `cks/_lab/`) |
| kubeadm cluster | Lima VMs `k8s-cp` and `k8s-w1` (see `labs/kubeadm/`). Used for upgrade, etcd, kubelet, certs. |
| Kubernetes version | `KUBE_VERSION` in `labs/versions.env`. Match the current exam version. |
| Context override | Every script honours `KUBE_CONTEXT`, default `kind-cka` (CKA) or `kind-cks` (CKS). |

## Scenario layout

One folder per scenario: `<track>/<domain>/NN-slug/`, for example `cka/troubleshooting/03-service-no-endpoints/`.

| File | Purpose |
| --- | --- |
| `README.md` | The lesson. Sections below, in this order. |
| `setup.sh` | Creates the broken or starting state. Idempotent. Only touches its own namespace unless the scenario needs cluster scope. |
| `verify.sh` | Exits 0 and prints `PASS` when solved. Exits 1 and prints `FAIL: <reason>` otherwise. This is the test. |
| `solution.sh` | Reference solution. Running `setup.sh && solution.sh && verify.sh` must pass. |
| `reset.sh` | Removes everything the scenario created. |

Namespace: `<track>-<domain-short>-NN`, for example `cka-ts-03`. Short names: `ts` troubleshooting, `ca` cluster-admin, `net` networking, `wl` workloads, `st` storage, `cs` cluster-setup, `ch` cluster-hardening, `sh` system-hardening, `mv` microservice-vulns, `sc` supply-chain, `rt` runtime.

Scenarios that need the kubeadm lab say so in the first line of `README.md` (`Lab: kubeadm`) and their scripts run commands through `labs/kubeadm/ssh.sh <node> -- <cmd>`.

### README sections (in order)

1. `# NN. Title` then one line: `Lab: kind-cka | kind-cks | kubeadm` and `Status: not run`.
2. **Scenario**: what is broken or needed, in plain words, like an exam task.
3. **Solution**: the working fix, as commands. Show it first.
4. **Explanation**: every field and command: what it does, why it is needed, how to check it.
5. **Break it and redo**: how to break it again, then redo it against a stopwatch.
6. **Timed results**: table `| Date | Attempt | Time | Notes |` left empty. Only real stopwatch times go here.
7. **Cloud Foundation tie-back**: where this shows up in landing zone, account vending, Terraform, networking, security or cost work. Public or invented examples only.

## Script rules

- Bash, `#!/usr/bin/env bash`, `set -euo pipefail`.
- Clean under `shellcheck`.
- Use `kubectl --context "${KUBE_CONTEXT:-kind-cka}"` (or `kind-cks`). Never rely on the current context.
- Pin image tags. No `latest`.
- Shared helpers live in `lib/common.sh` (source with a path relative to the script).
- Tests before code. For lab and tooling scripts, write the bats or pytest test first. For scenarios, `verify.sh` is the test and is written before `solution.sh`.

## Terraform rules

- `for_each` over `count`. No hardcoded account IDs, AMIs or ARNs. Use variables or data sources.
- `terraform fmt` clean. `terraform test` files under `tests/` using `mock_provider` so they run with no cloud credentials.
- Anything that costs money has `Cost:` and `Status: not run` at the top of its README. A budget alarm is created before any paid resource.

## Content rules

- Nothing from any employer: no account IDs, repo names, org names, internal docs. Invented names only (for example `acme-sandbox`).
- No secrets. Use placeholders like `<your-account-id>`.
- No em dashes. No emojis.
