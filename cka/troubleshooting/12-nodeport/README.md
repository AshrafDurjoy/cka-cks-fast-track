# 12. NodePort Service on the wrong protocol

Lab: kind-cka
Status: not run

## Scenario

In `cka-ts-12`, Service `web` is a NodePort on 30812. Pods are Ready, endpoints exist, the port numbers are right, and still nothing answers. Fix the Service. Writing a NodePort from scratch is covered in `cka/networking/02-nodeport`; this one is about reading what is already there.

```bash
cka/troubleshooting/12-nodeport/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-12 get svc web                          # PORT(S) 80:30812/UDP
kubectl -n cka-ts-12 get endpointslices -l kubernetes.io/service-name=web
kubectl -n cka-ts-12 exec client -- wget -qO- -T 3 http://web   # times out
kubectl -n cka-ts-12 patch svc web --type=json -p '[{"op":"replace","path":"/spec/ports/0/protocol","value":"TCP"}]'
kubectl -n cka-ts-12 get svc web                          # 80:30812/TCP
kubectl -n cka-ts-12 exec client -- wget -qO- -T 3 http://web   # Welcome to nginx
docker exec cka-worker curl -s -m 3 localhost:30812 | head -3    # node port works too (kind nodes are containers)
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `ports[].protocol` | TCP (default), UDP or SCTP. kube-proxy only forwards the protocol you name. HTTP is TCP | `get svc` shows `/UDP` |
| `ports[].port` | Port on the ClusterIP | `get svc` |
| `ports[].nodePort` | Port opened on every node, default range 30000-32767 | `get svc`, then call `<node-ip>:<nodePort>` |
| `ports[].targetPort` | Port on the pod | EndpointSlice ports |

The lesson is to read every column of `kubectl get svc`, not just the numbers. `80:30812/UDP` has the fault in plain sight. DNS is the common real case that needs both: CoreDNS Services list port 53 twice, once UDP and once TCP.

## Break it and redo

```bash
cka/troubleshooting/12-nodeport/reset.sh
cka/troubleshooting/12-nodeport/setup.sh
cka/troubleshooting/12-nodeport/verify.sh   # after your fix
```

Variant: add a second port entry instead of changing the first (one UDP, one TCP, each with a `name`, which is required once there are two).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same as a security group or network ACL rule that opens the right port on the wrong protocol, or an NLB listener created as UDP. Every field matches the design doc except the one you skimmed. Network reviews should read protocol and port as one value.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
