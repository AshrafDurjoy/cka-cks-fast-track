# Lab run order for a 16 GB RAM, 512 GB disk Mac

Status: not run. Target: MacBook Pro 16-inch 2021, M1 Pro 10-core, 16 GB RAM, 512 GB SSD. All memory and disk figures below are estimates from reading the manifests and install scripts. Nothing was measured. Write real numbers into the last column the first time you run each lab.

## The three rules

1. One cluster at a time. Delete it before starting the next lab.
2. Size the container VM for the lab, not for the biggest lab: `colima start --cpu 6 --memory 8 --disk 60` for most labs, `--memory 10` for the two heavy ones. macOS needs the rest, and it swaps to the SSD when short.
3. Stop Colima before the bare-metal lab. Colima and Lima VMs both take RAM from the same 16 GB.

## Between every lab

```bash
kind delete clusters --all
docker system prune -f          # add -a to drop unused images too (re-pulls next time)
df -h ~ | tail -1               # keep at least 50 GB free
```

Watch Memory Pressure in Activity Monitor. Green or yellow is fine. Red means close apps before going on.

## Order

| Step | Labs | Needs | Cluster | Measured (fill in) |
| --- | --- | --- | --- | --- |
| 0 | `make test`, every `tests/unit`, `integration.sh` and speed test. Go, Python, Rust builds. No cluster at all. | Under 1 GB | none | |
| 1 | CKA and CKS labs, `cka/**`, `cks/**` | Colima 8 GB, 10 GB disk | `cka` (CKS uses its own `cks` cluster, so delete `cka` first) | |
| 2 | Light platform labs: `platform/golden-path`, `ai-infra/mcp`, `ai-infra/llm-d`, `ai-infra/llm-gateway`, `gpu/dra`, `gpu/fleet-health`, `gpu/networking`, `gpu/binpack`, `finops/gpu-idle`, `ai-infra/lws`, `ai-infra/vllm-upgrade` | Colima 8 GB, about 5 GB disk each | `cka` | |
| 3 | Add-on labs on one cluster: `security/attestations` (Kyverno), `ai-infra/predictive-scaling` (KEDA), `ai-infra/kubeflow-trainer`, `security/agent-sandbox` (gVisor), `observability/otel` (Collector plus Tempo) | Colima 8 GB, 4 GB free RAM, 10 GB disk each | `cka`, recreate between labs | |
| 4 | `ai-infra/kueue-tas` (4 kind workers) | Colima 8 GB, 5 GB free RAM, 12 GB disk | `tas` | |
| 5 | `gpu/scheduler-bakeoff`, one arm at a time: kueue, then volcano, then kai. Delete the cluster between arms. | Colima 8 GB, 4 GB free RAM, 10 GB disk | `bakeoff` | |
| 6 | `ai-infra/kserve` (cert-manager, Knative, Kourier, KEDA, KServe) | Colima 10 GB, 5 GB free RAM, 15 GB disk. Close Chrome. | `cka` | |
| 7 | `ai-infra/kueue-tas` with `MULTIKUEUE=1` (two clusters) | Colima 10 GB, 8 GB free RAM, 15 GB disk. Close Chrome. | `tas` and `tas-worker` | |
| 8 | `labs/baremetal` (3 Lima VMs at 3 GiB each, 9 GiB total) | `colima stop` first. 10.5 GB free RAM, 30 GB disk. Close Chrome. | Lima, context `bm` | |
| 9 | `labs/kubeadm` (Lima, 2 nodes) | `colima stop` first. 2 VMs at 4 GiB each (8 GiB), so 9.5 GB free RAM, 25 GB disk. | Lima | |

Steps 6 to 8 are the tight ones. If memory pressure goes red, stop, free memory and retry. Do not let swap carry them: Knative and Istio-style pods stall when swapped.

## What the guard does

The heavy scripts call `require_resources` from `lib/resources.sh` before they start anything. It reads free memory and free disk (and the Colima VM size when `docker info` answers), prints what it found, and stops with the fix if one is short.

| Script | Wants free RAM | Wants free disk | Wants VM memory |
| --- | --- | --- | --- |
| `labs/baremetal/up.sh` | 10500 MB | 30 GB | not used (Lima) |
| `labs/kubeadm/up.sh` (after the dry-run exit) | 9500 MB | 25 GB | not used (Lima) |
| `ai-infra/kserve/install.sh` | 5000 MB | 15 GB | 6144 MB |
| `ai-infra/kueue-tas/tests/e2e.sh` | 5000 MB | 12 GB | 6144 MB |
| same, with `MULTIKUEUE=1` | 8000 MB | 15 GB | 9216 MB |
| `gpu/scheduler-bakeoff/install-arm.sh` | 4000 MB | 10 GB | 4096 MB |
| `security/agent-sandbox/install.sh` | 4000 MB | 10 GB | 4096 MB |
| `observability/otel/install.sh` | 4000 MB | 10 GB | 4096 MB |
| `ai-infra/kubeflow-trainer/install.sh` | 4000 MB | 10 GB | 4096 MB |

Free memory means free plus inactive plus speculative pages from `vm_stat`. The thresholds are my estimates, not measurements. Change them in the script after your first real run.

Overrides: `SKIP_RESOURCE_CHECK=1` skips the check. `RESOURCE_CHECK_WARN_ONLY=1` prints the problem and carries on.

The install scripts check their pinned versions first, so an unpinned install still reports the pin error, not a memory error.

## Disk budget (512 GB)

| Item | Estimate |
| --- | --- |
| macOS, apps, this repo | 120 to 180 GB |
| Colima VM disk | 60 GB cap |
| Lima VMs for the bare-metal lab | 3 x 20 GiB cap, less when sparse |
| Free space to keep | 50 GB or more |

If disk gets short: `kind delete clusters --all`, `docker system prune -a -f`, `limactl delete bm-cp bm-w1 bm-w2`.

## Items added in the second build loop

See `docs/loop-2-index.md` for B73 to B90: what each one is, which levels ran offline, what needs the M1 and a rough memory estimate. Most are small tools that need no cluster. The ones that need one are mapped onto the steps above: B73, B75, B78, B82, B86, B89 fit step 1 (one kind cluster `cka`, Colima 8 GB), B74 and B81 need extra installs on kind, and B83, B84, B85 need the kubeadm lab (step 9, with Colima stopped).
