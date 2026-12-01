# 06. NetworkPolicy egress: allow only DNS and one Service

Lab: kind-cka
Status: not run

## Scenario

Namespace `cka-net-06` has pod `client` (label `app=client`) and two Services: `api` (pods `app=api`, http-echo on 5678, Service port 80) and `other` (pods `app=other`, same shape). Security wants `client` to talk to `api` and nothing else, but name resolution must keep working.

Task: create NetworkPolicy `client-egress` in `cka-net-06` so that pods `app=client` can only send:

- DNS (UDP and TCP 53) to the CoreDNS pods in `kube-system`,
- TCP to the `api` pods on their container port.

CNI assumption: kindnet enforces NetworkPolicy, including egress, from kind v0.24.0. If `other` is still reachable after the fix, your CNI is not enforcing. Fallback: recreate the cluster with `networking.disableDefaultCNI: true` and `podSubnet: 192.168.0.0/16` in `labs/kind-config.yaml`, then `kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.29.1/manifests/calico.yaml`.

## Solution

```bash
# Status: not run
kubectl apply -f - <<'YAML'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: client-egress
  namespace: cka-net-06
spec:
  podSelector:
    matchLabels:
      app: client
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
          podSelector:
            matchLabels:
              k8s-app: kube-dns
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
    - to:
        - podSelector:
            matchLabels:
              app: api
      ports:
        - protocol: TCP
          port: 5678
YAML
kubectl -n cka-net-06 exec client -- curl -s -m 3 http://api            # api-ok
kubectl -n cka-net-06 exec client -- sh -c 'curl -s -m 3 http://other; echo rc=$?'   # rc=28
```

## Explanation

- `policyTypes: [Egress]`: this policy governs outbound traffic only. Once a pod is selected for Egress, everything not explicitly allowed is dropped, DNS included. Forgetting DNS is the classic mistake: then every name lookup fails and curl reports `Could not resolve host` (exit code 6) instead of a timeout.
- First `egress` rule: `to` has one list item that contains both `namespaceSelector` and `podSelector`. That is an AND: pods labelled `k8s-app=kube-dns` inside the namespace named `kube-system`. If you put a dash before `podSelector`, it becomes OR, and the policy would allow port 53 to any `kube-dns` labelled pod in `cka-net-06` or to every pod in `kube-system`.
- `kubernetes.io/metadata.name`: automatic, immutable namespace label set by the API server. Safer than a custom label.
- `ports` UDP and TCP 53: DNS uses UDP normally and TCP for large answers and retries. Allow both.
- Second rule: `podSelector: app=api` with no namespaceSelector means pods in the policy's own namespace.
- `port: 5678`, not 80. NetworkPolicy is evaluated after kube-proxy translated the Service IP to the pod IP and target port. Writing the Service port here is the second classic mistake.
- Why not allow the Service by IP with `ipBlock`? ClusterIPs are virtual. Depending on the CNI, policy may never see the ClusterIP. Always select pods.
- CoreDNS pods carry `k8s-app=kube-dns` for historical reasons. Check with `kubectl -n kube-system get pods --show-labels`.

How to check:

```bash
# Status: not run
kubectl -n cka-net-06 describe netpol client-egress
kubectl -n kube-system get pods -l k8s-app=kube-dns -o wide
kubectl -n cka-net-06 exec client -- sh -c 'curl -s -m 3 http://other; echo rc=$?'
```

curl exit codes tell you which layer failed: `6` DNS blocked, `28` timeout (packet dropped by policy), `7` connection refused (reached the pod, nothing listening).

What `verify.sh` tests: `client` gets `api-ok` from `http://api` (proves DNS and the api rule), and `http://other` fails with exit code 28 (proves DNS still resolves but the connection is dropped).

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-06 delete netpol client-egress
./verify.sh    # FAIL: other is reachable
```

Now write the policy without the DNS rule first, observe exit code 6 for both Services, then add the DNS rule. Time the full redo.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the egress design you do for workload VPCs: deny by default at the security group and Network Firewall layer, then allow the Route 53 Resolver (VPC+2 or inbound resolver endpoints) and the one dependency the workload needs, such as a PrivateLink endpoint for an internal API. Teams who lock down egress and forget the resolver see the same symptom here, every name fails. The AND versus OR selector trap is the Kubernetes version of an overly broad security group rule referencing a whole shared services CIDR instead of the resolver endpoint ENIs. And "use the pod port, not the Service port" mirrors "the security group on the target must allow the target port, not the listener port".

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
