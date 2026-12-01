# 05. Service with no endpoints, then the wrong targetPort

Lab: kind-cka
Status: not run

## Scenario

In namespace `cka-ts-05`, Deployment `api` runs two healthy nginx pods, but `wget http://api` from pod `client` times out. Fix the Service `api` (not the Deployment) so the client gets the nginx welcome page. There are two faults.

```bash
cka/troubleshooting/05-service-no-endpoints/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-05 get endpointslices -l kubernetes.io/service-name=api   # ENDPOINTS <unset>
kubectl -n cka-ts-05 describe svc api        # Selector: app=api-server, TargetPort: 8080/TCP
kubectl -n cka-ts-05 get pods --show-labels  # pods are app=api
kubectl -n cka-ts-05 patch svc api --type=merge -p '{"spec":{"selector":{"app":"api"}}}'
kubectl -n cka-ts-05 get endpointslices -l kubernetes.io/service-name=api   # 10.244.x.x:8080 now
kubectl -n cka-ts-05 exec client -- wget -qO- -T 3 http://api              # still fails: nothing on 8080
kubectl -n cka-ts-05 patch svc api --type=json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":80}]'
kubectl -n cka-ts-05 exec client -- wget -qO- -T 3 http://api              # Welcome to nginx
```

Exam-speed alternative: delete and re-expose, which builds the selector from the Deployment for you:

```bash
kubectl -n cka-ts-05 delete svc api
kubectl -n cka-ts-05 expose deploy api --port 80 --target-port 80
# preview first: add --dry-run=client -o yaml
```

## Explanation

A Service is a stable virtual IP plus a selector. The EndpointSlice controller finds Ready pods whose labels match `spec.selector` and writes their IPs and the target port into EndpointSlices. kube-proxy (or the CNI's replacement) turns those into forwarding rules.

| Field | What it does | How to check |
| --- | --- | --- |
| `spec.selector` | Label query for backend pods. Must match pod template labels, not the Deployment's own labels. Exact match on every key. | `kubectl get pods -l app=api` returns the pods you expect. |
| `spec.ports[].port` | Port on the Service IP that clients use (`http://api:80`). | `kubectl get svc`. |
| `spec.ports[].targetPort` | Port on the pod that traffic is sent to. A number, or the name of a `containerPort` (here `http`). Names survive a port change in the pod spec. | Endpoint port in `kubectl get endpointslices` must match what the container listens on. |
| `containerPort` | Informational in the pod spec, but required for named targetPorts. | `kubectl get pod -o yaml`. |
| EndpointSlice label `kubernetes.io/service-name` | Links slices to their Service. | `kubectl get endpointslices -l kubernetes.io/service-name=api -o wide`. |

The two failure signatures, learn them apart:

1. No endpoints (`<unset>` or empty): selector mismatch, or no pod is Ready (failing readiness probe). Compare `describe svc` Selector to `get pods --show-labels`.
2. Endpoints exist but connection refused or timeout: wrong `targetPort`, app listening on a different port, or a NetworkPolicy (scenario 12). Test the pod directly: `kubectl exec client -- wget -qO- -T 3 http://<pod-ip>:80`.

`kubectl get endpoints` still works but the Endpoints API is deprecated since v1.33; use EndpointSlices.

## Break it and redo

```bash
cka/troubleshooting/05-service-no-endpoints/reset.sh
cka/troubleshooting/05-service-no-endpoints/setup.sh
cka/troubleshooting/05-service-no-endpoints/verify.sh   # after your fix
```

Variants: add a readinessProbe on port 8080 to the Deployment (pods run but never become endpoints); change the pod label instead of the Service and see the ReplicaSet create new pods.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A Service with no endpoints is an ALB target group with zero healthy targets. A selector mismatch is the target group pointing at the wrong Auto Scaling group tag; a wrong targetPort is the target group registered on port 8080 when the app listens on 80, so health checks fail.

- Same debugging order in both worlds: does the front door have targets (endpoints / registered targets), are the targets healthy (readiness / health check), is traffic allowed (NetworkPolicy / security groups and NACLs).
- In a hub-and-spoke Transit Gateway design the same pattern shows up one level up: the route exists but the attachment's VPC route table or security group does not allow the port. Check each hop, never assume.
- Tag and label discipline is a guardrail. A tagging policy in AWS Organizations and a label convention enforced by admission (Kyverno or ValidatingAdmissionPolicy) prevent both bugs at the source.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
