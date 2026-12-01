# Worksheet: trace one request, then break things on purpose

Status: not run. Write the real output in each blank. If a command is missing in the debug image, write that down too.

Open a root shell in the node's network and process namespaces (image tag not checked):

```bash
NODE=$(kubectl -n lnx-01 get pod -l app=web -o jsonpath='{.items[0].spec.nodeName}')
kubectl debug node/$NODE -it --image=nicolaka/netshoot:v0.13 -- bash
# the node's filesystem is at /host
```

## Part A: one request, hop by hop

| # | Question | Command | Your output |
| --- | --- | --- | --- |
| 1 | What is the Service's virtual IP and port? | `kubectl -n lnx-01 get svc web` | |
| 2 | Which pod IPs are behind it? | `kubectl -n lnx-01 get endpointslices -l kubernetes.io/service-name=web -o wide` | |
| 3 | Which iptables chain matches the Service IP? (kube-proxy iptables mode) | `iptables-save -t nat \| grep <service-ip>` | |
| 4 | How does traffic get split between pods? | `iptables-save -t nat \| grep -A3 KUBE-SVC-` (look for `--probability`) | |
| 5 | Where is the DNAT to a pod IP? | `iptables-save -t nat \| grep KUBE-SEP- \| grep DNAT` | |
| 6 | Is a connection tracked right now? | `conntrack -L -d <service-ip> 2>/dev/null \| head` | |
| 7 | Which interface leads to the web pod? | `ip route get <pod-ip>` | |
| 8 | Can you see the packets? | `tcpdump -ni <that interface> port 80 -c 10` | |
| 9 | How does the pod resolve `web`? | `kubectl -n lnx-01 exec client -- cat /etc/resolv.conf` | |

Write the path in one line: client pod -> ? -> ? -> ? -> web pod.

## Part B: processes, signals and memory

| # | Question | Command | Your output |
| --- | --- | --- | --- |
| 10 | Which processes run on the node for the web containers? | `ps -ef \| grep nginx` (in the node debug shell) | |
| 11 | What does nginx do at start? | `strace -f -e trace=openat,bind,listen -p <nginx pid>` for a few seconds, or on a fresh start | |
| 12 | What happens on delete? | `kubectl -n lnx-01 delete pod <web pod>` and watch: preStop sleep 5, then SIGTERM, then SIGKILL after the grace period | |
| 13 | Why did `hog` die? | `kubectl -n lnx-01 get pod hog -o jsonpath='{.status.containerStatuses[0].state.terminated}'` | |
| 14 | Where is the kernel's side of the story? | `dmesg \| grep -i oom \| tail` (node shell; may need privileges) | |
| 15 | Which cgroup limit applied? | `cat /host/sys/fs/cgroup/.../memory.max` for the hog container (path depends on cgroup v2 layout, not checked) | |

## Part C: break and explain

1. Scale web to 0. Repeat steps 3 to 6. What changes in iptables, and what does the client see?
2. Delete one web pod while `tcpdump` runs. Do you see resets or retries?
3. Raise `hog`'s limit to 128Mi. Does it still die? Why?
