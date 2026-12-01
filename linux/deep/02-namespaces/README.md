# Namespaces: what a container really is (M26)

Lab: kind-cka on the M1 (free). Namespace `lnx-deep-02`.
Status: not run

## Scenario

Pod `pair` has an `app` and a `sidecar` container. The sidecar must see the app's processes. Find out which Linux namespaces the two containers share, then change the pod so they also share PIDs.

## Solution

```bash
./setup.sh
kubectl -n lnx-deep-02 exec pair -c sidecar -- ps          # only its own sleep
./solution.sh                                               # shareProcessNamespace: true, pod recreated
./verify.sh
# From the node: compare namespace inodes of the two container processes
docker exec cka-worker sh -c 'for p in $(pgrep -f "sleep 360"); do echo $p; ls -l /proc/$p/ns | awk "{print \$9, \$11}"; done'
# Enter only the network namespace of a pod from the node
docker exec -it cka-worker sh -c 'nsenter -t $(pgrep -f "sleep 3601") -n ip addr'
# Make your own namespaces in the Colima VM
colima ssh -- sudo unshare --pid --fork --mount-proc sh -c 'ps'
```

## Explanation

| Namespace | Shared inside a pod? | Effect |
| --- | --- | --- |
| net | Yes (the pause container holds it) | Same IP, same ports, talk over localhost |
| ipc, uts | Yes | Shared memory, same hostname |
| pid | No, unless `shareProcessNamespace: true` | Each container is PID 1 in its own view |
| mnt | No | Separate filesystems; share through volumes |
| cgroup | Per container | Each sees its own cgroup as the root (lesson 01) |
| user | Off by default (`hostUsers: false` turns it on, feature state not checked) | Root in the container is root on the host without it |

Interview point: a container is a process with namespaces, cgroups, capabilities and seccomp around it. `kubectl debug --target` works by joining the target's PID namespace.

## Break it and redo

1. With the PID namespace shared, `kill` the app's sleep from the sidecar and watch the restart count.
2. Use `nsenter -t <pid> -n tcpdump -ni eth0` from the node to capture a pod's traffic without a sidecar.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Isolation boundaries again: an account is a strong boundary, a VPC a network one, a namespace a weak one. Know which boundary each control relies on before you trust it for tenants.

## Sources

- Linux man pages `namespaces(7)`, `nsenter(1)`, `unshare(1)`: not opened this cycle, not checked.
- Kubernetes docs "Share Process Namespace between Containers in a Pod": not opened this cycle, not checked.
