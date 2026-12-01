# TCP states, port exhaustion and conntrack (M26)

Lab: kind-cka on the M1 (free). Namespace `lnx-deep-03`.
Status: not run

## Scenario

Pod `client` makes many short outgoing connections and starts failing with `EADDRNOTAVAIL` (no free source ports, sockets stuck in TIME_WAIT). Widen its local port range to `1024 65000` for this pod only, without a privileged container. Then read the node's connection tracking table.

## Solution

```bash
./setup.sh
./solution.sh            # spec.securityContext.sysctls: net.ipv4.ip_local_port_range
./verify.sh
# On the node:
kubectl debug node/cka-worker -it --image=nicolaka/netshoot:v0.13 -- bash
ss -s                                   # socket totals by state
ss -tan state time-wait | wc -l         # TIME_WAIT count
conntrack -C                            # entries in use
cat /proc/sys/net/netfilter/nf_conntrack_max
conntrack -L -p tcp --dport 80 | head   # NAT for Service traffic
```

## Explanation

| Thing | What it is | When it bites |
| --- | --- | --- |
| TIME_WAIT | Closer of a TCP connection keeps the 4-tuple for 2xMSL | Many short client connections to one destination use up source ports |
| `ip_local_port_range` | Source ports the kernel may pick | Default range is about 28,000 ports (not checked for this kernel) |
| Fixes | Connection reuse (keep-alive, pooling) first; wider range; more destination IPs | Pooling is the real fix; sysctls buy headroom |
| Safe sysctls | Namespaced and allowed by default for pods (port range, tcp_syncookies, ping_group_range and others, list not checked) | Unsafe ones need kubelet `--allowed-unsafe-sysctls` |
| conntrack | Kernel table of tracked flows, used by kube-proxy iptables NAT | Table full drops new packets: `nf_conntrack: table full` in dmesg |
| SYN backlog, `somaxconn` | Pending connections queue | Bursts of new connections drop SYNs |

Interview point: say the TCP states in order (SYN_SENT, ESTABLISHED, FIN_WAIT, TIME_WAIT on the closer; CLOSE_WAIT on the side that has not closed). CLOSE_WAIT piling up means your app forgets to close sockets.

## Break it and redo

1. Set the range to `60000 60010` and run `for i in $(seq 50); do wget -q -O- http://kubernetes.default 2>&1 | head -c0; done`: watch failures once 11 ports are in TIME_WAIT.
2. Lower `nf_conntrack_max` on a node (in the Colima VM) and find the drop message in `dmesg`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

NAT gateway port exhaustion (`ErrorPortAllocation`) is the same problem one layer up: too many connections to one destination through one source IP. Same fixes: reuse connections, add IPs.

## Sources

- Kubernetes docs "Using sysctls in a Kubernetes Cluster": not opened this cycle, not checked.
- Linux kernel docs `ip-sysctl` and `nf_conntrack-sysctl`, man page `ss(8)`: not opened this cycle, not checked.
