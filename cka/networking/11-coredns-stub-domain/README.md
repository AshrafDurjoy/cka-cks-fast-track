# 11. CoreDNS stub domain: forward a private zone

Lab: kind-cka
Status: not run

## Scenario

A team runs its own DNS server for the private zone `acme.internal`. In the lab it is a small CoreDNS Deployment `acme-dns` in `cka-net-11`, exposed by Service `acme-dns` on port 53 (UDP and TCP). It answers `db.acme.internal -> 10.20.30.40`. Pods in the cluster cannot resolve `db.acme.internal` today, because cluster CoreDNS forwards unknown names to the node's resolver.

Task: edit the cluster CoreDNS configuration (ConfigMap `coredns` in `kube-system`) so queries for `acme.internal` are forwarded to the `acme-dns` Service IP. Prove it with `nslookup db.acme.internal` from pod `dnsutils` (`registry.k8s.io/e2e-test-images/jessie-dnsutils:1.3`). Cluster DNS must keep working.

This scenario changes a cluster-wide object. `reset.sh` removes the change.

## Solution

```bash
# Status: not run
kubectl -n cka-net-11 get svc acme-dns -o jsonpath='{.spec.clusterIP}{"\n"}'   # for example 10.96.120.15
kubectl -n kube-system edit configmap coredns
```

Append a new server block after the closing `}` of the `.:53` block (use the IP from the first command):

```
acme.internal:53 {
    errors
    cache 30
    forward . 10.96.120.15
}
```

Then:

```bash
# Status: not run
kubectl -n kube-system rollout restart deployment coredns     # or wait for the reload plugin
kubectl -n kube-system rollout status deployment coredns
kubectl -n cka-net-11 exec dnsutils -- nslookup db.acme.internal
kubectl -n cka-net-11 exec dnsutils -- nslookup kubernetes.default.svc.cluster.local
```

`solution.sh` does the same edit non-interactively and wraps the block in `# cka-net-11 begin` and `# cka-net-11 end` comments so `reset.sh` can remove it.

## Explanation

The default kind Corefile has one server block, `.:53 { ... }`, which handles every zone with these plugins: `errors`, `health`, `ready`, `kubernetes cluster.local in-addr.arpa ip6.arpa` (answers Service and pod records), `prometheus :9153`, `forward . /etc/resolv.conf` (everything else goes to the node resolver), `cache 30`, `loop`, `reload`, `loadbalance`.

The new block:

- `acme.internal:53`: a server block for that zone on port 53. CoreDNS picks the most specific matching zone, so `db.acme.internal` goes here and everything else still goes to `.:53`.
- `errors`: log errors to stdout (`kubectl -n kube-system logs deploy/coredns`).
- `cache 30`: cache answers up to 30 seconds. Lower it while testing changes upstream.
- `forward . <ip>`: send queries for this zone to that upstream. Several IPs are allowed, `forward . 10.0.0.2 10.0.0.3`. You can use the Service ClusterIP because CoreDNS pods use cluster networking.
- Kubernetes before 1.12 used kube-dns with a `stubDomains` key in its ConfigMap. Exam tasks may still say "stub domain". With CoreDNS, the answer is a server block with `forward`, as above.

Reload behaviour: the `reload` plugin re-reads the Corefile when the mounted ConfigMap changes, but the kubelet can take up to about a minute to sync the file. `rollout restart` makes it immediate and also fails loudly if your Corefile has a syntax error: the new pods crash-loop and the old ones keep serving. Always check `rollout status` after editing CoreDNS.

The test pod:

- `jessie-dnsutils:1.3` is the image used in the Kubernetes "Debugging DNS Resolution" page. It has `nslookup` and `dig`.
- `nslookup db.acme.internal`: uses `/etc/resolv.conf`, so the query goes to the `kube-dns` Service, then CoreDNS, then the stub block, then `acme-dns`.
- The name has fewer than 5 dots (`ndots:5`), so the resolver first tries search suffixes like `db.acme.internal.cka-net-11.svc.cluster.local`. Those return NXDOMAIN from the `kubernetes` plugin, then the bare name is tried. Add a trailing dot (`db.acme.internal.`) to skip that.

How to check:

```bash
# Status: not run
kubectl -n kube-system get cm coredns -o jsonpath='{.data.Corefile}'
kubectl -n kube-system logs deploy/coredns --tail=20
kubectl -n cka-net-11 exec dnsutils -- dig +short db.acme.internal
kubectl -n cka-net-11 logs deploy/acme-dns       # the 'log' plugin shows each query it received
```

What `verify.sh` tests: the Corefile has an `acme.internal` block with `forward`, `nslookup db.acme.internal` returns `10.20.30.40`, and `nslookup kubernetes.default.svc.cluster.local` still works.

## Break it and redo

```bash
# Status: not run
./reset.sh && ./setup.sh
./verify.sh     # FAIL
```

Break variant: put the block inside the `.:53 { }` braces instead of after them, restart, and read the CoreDNS pod logs. Then fix and time a clean redo with `kubectl edit`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is a Route 53 Resolver forwarding rule. In a hub-and-spoke landing zone you create outbound resolver endpoints in the network account, a forwarding rule for `corp.acme.internal` pointing at on-premises DNS, and share the rule with every spoke account through RAM so VPCs reach it across the Transit Gateway. The CoreDNS server block is that rule, the `forward` IP is the target IP list, and the cluster-wide ConfigMap is the shared rule association. The risks match as well: one bad edit breaks name resolution for every workload, so changes go through review, rollout is watched, and you keep a known-good copy for rollback (here `reset.sh`, in AWS the previous Terraform state).

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
