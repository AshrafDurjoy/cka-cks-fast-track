# 14. Kubelet eviction settings and allocatable memory

Lab: none needed for the tool. The optional cluster step (`tests/e2e.sh`) uses the kind cluster `cka` or the kubeadm lab.

Status: not run

What ran: unit, integration, functional and performance levels ran offline on the work Mac. The cluster script is not run, and no kubelet ever read these files. Facts marked "not checked" are from search snippets or memory.

When a node runs short of memory, the kubelet starts evicting pods before the Linux OOM killer has to pick one. Two settings decide when, and what is left for pods in the first place.

## What the settings do (search snippets and memory, pages not opened)

- A hard threshold acts at once, with no grace period. Pods get a 0 second shutdown (snippet from the node-pressure eviction page).
- A soft threshold acts only after it has been crossed for a grace period you set. Pods then get up to `evictionMaxPodGracePeriod` seconds to stop (same snippet).
- The kubelet ranks pods to evict: those using more than they requested go first, then lower priority, then biggest overshoot (snippets; the model is in B89, `cka/workloads/10-who-dies`).
- Allocatable memory = capacity - kubeReserved - systemReserved - hard eviction threshold (node allocatable page, from memory, not opened).
- The upstream default hard memory threshold is 100Mi (from memory, not checked). Managed services can differ, so read your node's real config (see below).

## Files

| File | What it does |
| --- | --- |
| `evict_cfg.py` | Reads a KubeletConfiguration YAML, or the JSON from the kubelet `configz` endpoint. Lists mistakes and, with `--memory 16Gi`, prints the allocatable arithmetic. |
| `fake/` | `good.yaml`, `bad.yaml` (six mistakes on purpose) and `configz.json` (hand-written shape, not copied from a real node). |
| `tests/`, `acceptance.md` | The six test levels. |

## Use

```bash
python3 cka/cluster-admin/14-kubelet-eviction/evict_cfg.py cka/cluster-admin/14-kubelet-eviction/fake/bad.yaml
python3 cka/cluster-admin/14-kubelet-eviction/evict_cfg.py my-kubelet.yaml --memory 16Gi
# a live node (not run):
kubectl get --raw "/api/v1/nodes/NODE/proxy/configz" > configz.json
python3 cka/cluster-admin/14-kubelet-eviction/evict_cfg.py configz.json --memory "$(kubectl get node NODE -o jsonpath='{.status.capacity.memory}')"
```

On a kubeadm node the config file is usually `/var/lib/kubelet/config.yaml` (from memory, not checked).

## Scenario

A 16 GiB node has no reservations and the default hard threshold. A busy pod set takes nearly all of it. The OS has no room, the kubelet slows, the node goes NotReady. You are asked to make the node safe without losing capacity you cannot spare.

## Solution

1. Run the tool on the node's config. It warns `no-reserved`.
2. Set `kubeReserved` and `systemReserved` (500Mi each is a start, not a rule) and an `evictionHard` memory value you can defend.
3. Add a soft threshold above the hard one, with a grace period, so busy pods get a warning stage.
4. Run the tool again with `--memory 16Gi` and read the allocatable line. Compare it with `kubectl get node NODE -o jsonpath='{.status.allocatable.memory}'` after the kubelet restarts (not run).

## Explanation

Reserving memory lowers allocatable, so the scheduler places fewer pods. That is the point: it keeps room for the things that keep the node alive. The soft threshold lets the kubelet act while there is still time. The hard one is the last line before the OOM killer.

## Break it and redo

Delete the grace period for a soft threshold and run the tool: `soft-no-grace` is an error. The kubelet is said to refuse that file (from memory, not checked), so test it on a throwaway node first. Then set the hard memory threshold to 0 and read the warning.

## Timed results

Not measured. Target for the file edit and check: under 6 minutes.

## Cloud Foundation tie-back

Managed node groups hide these settings or set their own. Know what your platform sets before you size requests, and ask for the real allocatable figure, not the instance size.

## Limits

- Text checks only. A kubelet may accept or reject things this tool does not see.
- The signal list and the 100Mi default are from memory. Newer kubelets add signals.
- Percent and absolute values can only be compared for memory, and only when you pass `--memory`.
