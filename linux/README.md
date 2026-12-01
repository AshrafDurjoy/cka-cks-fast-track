# Linux and networking depth: trace a request through a node

Lab: kind-cka
Status: not run. Plan day 25. Roadmap M04 and M26. Networking is in 10 and Linux internals in 6 of the 20 counted ads; trading-firm ads required Linux in 5 of 6 (`docs/employers.md`).

## Scenario

A client pod calls `http://web` every second. Follow one request from the client, through DNS, the Service IP, kube-proxy's iptables rules and connection tracking, to a web pod on a node. Then watch Linux do its job with processes: graceful shutdown with signals, and a container killed by the out-of-memory killer.

```bash
linux/setup.sh
```

## Solution

Work through `worksheet.md` and fill in the real outputs. The short version:

```bash
kubectl debug node/cka-worker -it --image=nicolaka/netshoot:v0.13 -- bash
iptables-save -t nat | grep -E "KUBE-SVC|KUBE-SEP" | head      # Service -> endpoint chains
conntrack -L | grep <service-ip>                               # tracked connections
ip route get <pod-ip>                                         # which veth leads to the pod
tcpdump -ni <veth> port 80 -c 5                               # the packets themselves
kubectl -n lnx-01 get pod hog -o jsonpath='{.status.containerStatuses[0].state.terminated.reason}'   # OOMKilled
```

## Explanation

| Hop or concept | What happens | Tool |
| --- | --- | --- |
| DNS | `resolv.conf` points at the kube-dns Service; `web` expands to `web.lnx-01.svc.cluster.local` | `cat /etc/resolv.conf`, `nslookup` |
| Service IP | A virtual IP; nothing listens on it | `kubectl get svc` |
| kube-proxy (iptables mode) | `KUBE-SERVICES` matches the Service IP, jumps to `KUBE-SVC-*`, which picks a `KUBE-SEP-*` endpoint chain by probability, which DNATs to a pod IP | `iptables-save -t nat` |
| conntrack | Remembers the DNAT for the rest of the connection, so replies are translated back | `conntrack -L` |
| Routing to the pod | The node routes the pod IP to a veth pair whose other end is the pod's `eth0`; across nodes the CNI routes or encapsulates | `ip route`, `ip link` |
| tcpdump | See the SYN, the response and any resets | `tcpdump -ni <if>` |
| Signals | Delete runs `preStop`, then sends SIGTERM; after `terminationGracePeriodSeconds`, SIGKILL | `kubectl delete pod`, `kubectl get events` |
| OOM kill | The container's cgroup memory limit is hit; the kernel kills the biggest process; Kubernetes reports `OOMKilled`, exit 137 | `describe pod`, `dmesg` |
| strace | Shows the system calls a process makes: files opened, sockets bound | `strace -f -p <pid>` |

kube-proxy can also run in IPVS or nftables mode, and some CNIs (Cilium) replace it with eBPF; then the iptables chains are absent and you use the CNI's own tools (not checked for your kind version).

## Break it and redo

```bash
linux/reset.sh
linux/setup.sh
```

Then Part C of the worksheet, and a cold variant a week later: draw the request path on paper from memory, then check it against your worksheet.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the same skill as tracing a packet through a VPC: route tables, security groups and NACLs, a NAT, a load balancer's target, and VPC Flow Logs as your tcpdump. Interviewers for SRE and trading-firm roles ask for exactly this, hop by hop, with the tool you would use at each hop.

## Sources

- Kubernetes docs "Virtual IPs and Service Proxies", `nicolaka/netshoot` README, Linux man pages for `iptables`, `conntrack`, `tcpdump`, `strace` (`docs/enterprise-patterns.md` lists the Kubernetes docs): not opened this cycle, not checked.
