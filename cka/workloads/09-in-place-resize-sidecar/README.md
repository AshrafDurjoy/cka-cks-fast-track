# In-place resize of a native sidecar (Kubernetes v1.37) (backlog B50)

Lab: kind-cka v1.37 on the M1. Free. Namespace `cka-wl-09`.
Status: not run. Facts from sweep cycle 20 snippets (not opened): resizing goes through the pod's `resize` subresource; in-place resize is stable since v1.35; sidecars (restartable init containers) can be resized, ordinary init containers cannot; v1.37 highlights list in-place resize for init and sidecar containers.

## Scenario

The `log-shipper` sidecar is throttled at 50m CPU and logs fall behind. Recreating the pod would drop the web container's connections. Give the sidecar 200m CPU in place: same pod, no restart.

## Solution

```bash
./setup.sh
kubectl -n cka-wl-09 patch pod app --subresource resize --type=strategic -p \
  '{"spec":{"initContainers":[{"name":"log-shipper","resources":{"requests":{"cpu":"200m"},"limits":{"cpu":"200m"}}}]}}'
kubectl -n cka-wl-09 get pod app -o jsonpath='{.status.initContainerStatuses[0].resources}'
./verify.sh
```

## Explanation

| Piece | Meaning |
| --- | --- |
| `restartPolicy: Always` on an init container | A native sidecar: starts before the app, keeps running beside it |
| `--subresource resize` | Resizes go through their own subresource; a plain `kubectl edit` of resources is refused |
| `spec` vs `status` resources | `spec` is what you asked for; `status...resources` is what the kubelet applied |
| `resizePolicy: NotRequired` for CPU | Change the cgroup without restarting the container (memory often needs `RestartContainer`) |
| Conditions `PodResizePending`, `PodResizeInProgress` | Pending means the node cannot fit it now (or Infeasible); InProgress means the kubelet is applying it |
| QoS cannot change | Keep requests equal to limits on a Guaranteed pod, or the resize is rejected |

Exam angle: in-place resize is in the CKA and CKAD curriculum era of v1.35 onward; the `--subresource resize` flag and reading `status` are the two things people miss.

## Break it and redo

1. Patch only `limits.cpu` to 200m and keep requests at 50m: read why it is refused (QoS change).
2. Ask for 64 CPUs: watch `PodResizePending` with reason Infeasible.
3. Try the same patch on an ordinary init container and read the error.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

The same as resizing an instance without replacing it, where the platform allows it: cheaper than a rebuild, but only within what the host can give.

## Sources

- Kubernetes docs "Resize CPU and Memory Resources assigned to Containers", "Sidecar Containers"; kubernetes/kubernetes PR 128367 (resize for sidecar containers); v1.37 highlights (perfectscale.io snippet): seen as snippets in sweep cycle 20, not opened, not checked.
