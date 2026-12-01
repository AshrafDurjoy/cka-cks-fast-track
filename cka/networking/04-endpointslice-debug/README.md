# 04. Debug a Service with no working endpoints

Lab: kind-cka
Status: not run

## Scenario

Namespace `cka-net-04` has Deployment `api` (2 pods, `hashicorp/http-echo:1.0.0` replying `api-ok` on port 5678) and Service `api` on port 80. Pods are Running, but `curl http://api` from pod `client` fails. There are two separate faults in the Service. Fix the Service only. Do not change the Deployment.

## Solution

```bash
# Status: not run
NS=cka-net-04
kubectl -n $NS get svc api -o wide                                   # SELECTOR column
kubectl -n $NS get pods --show-labels                                 # real labels
kubectl -n $NS get endpointslices -l kubernetes.io/service-name=api   # ENDPOINTS <unset>
kubectl -n $NS patch svc api --type merge -p '{"spec":{"selector":{"app":"api"}}}'
kubectl -n $NS get endpointslices -l kubernetes.io/service-name=api -o wide   # now 2 IPs, port 8080
kubectl -n $NS get pod -l app=api -o jsonpath='{.items[0].spec.containers[0].ports}{"\n"}'
kubectl -n $NS patch svc api --type json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":5678}]'
kubectl -n $NS exec client -- curl -s -m 5 http://api
```

## Explanation

The two faults set by `setup.sh`:

1. `spec.selector` is `app: api-v2`. No pod has that label, so the EndpointSlice controller writes no endpoints. Symptom: `kubectl get endpointslices` shows `<unset>` and `kubectl describe svc api` shows `Endpoints: <none>`.
2. `spec.ports[0].targetPort` is `8080`. After the selector fix the EndpointSlice lists the pod IPs with port 8080, but nothing listens there. Symptom: endpoints exist, but curl gets `connection refused`.

The order matters: always check endpoints first (is anything selected?) and then the port (is the selected thing listening where we send traffic?).

Objects and fields:

- `Service.spec.selector`: a map of labels. All must match (logical AND). It must match pod labels (`spec.template.metadata.labels` on the Deployment), not the Deployment's own labels.
- `EndpointSlice`: the current API for endpoints (`discovery.k8s.io/v1`). One Service can have several slices (max 100 endpoints each by default). The label `kubernetes.io/service-name=<svc>` links them to the Service. The legacy `Endpoints` object still exists and is mirrored, and `kubectl get endpoints` prints a deprecation warning in recent versions, so learn the slice command.
- `endpoints[].conditions.ready`: true only when the pod's readiness probe passes. A pod that is Running but not Ready is in the slice with `ready: false` and receives no traffic.
- `ports[].port` in the slice is the target port, not the Service port.
- `kubectl patch --type merge`: merges a JSON object into the resource. Good for maps like `selector`. Note a merge patch on a map adds keys, it does not remove other keys. If the wrong selector had an extra key, use `kubectl edit` or a JSON patch.
- `kubectl patch --type json`: RFC 6902 operations. Needed for list items such as `ports/0`.
- `kubectl edit svc api` is usually fastest in the exam: fix both in one edit.

Quick checks list (memorise):

```bash
# Status: not run
kubectl -n cka-net-04 describe svc api | grep -E 'Selector|TargetPort|Endpoints'
kubectl -n cka-net-04 get endpointslices -l kubernetes.io/service-name=api -o yaml | grep -A3 conditions
kubectl -n cka-net-04 exec client -- curl -s -m 3 http://<pod-ip>:5678   # bypass the Service
```

Curling the pod IP directly splits the problem in two: if the pod answers but the Service does not, the fault is in the Service (selector, port, endpoints). If the pod does not answer, the fault is in the pod.

Other causes of "no endpoints" you should rule out in the same pass:

- Pods are not Ready (failing readiness probe). Endpoints appear with `ready: false`.
- The Service is in a different namespace from the pods. Selectors never cross namespaces.
- The Service has no selector at all. Then Kubernetes creates no slices and expects you to manage them (used for external backends).
- A NetworkPolicy blocks the client. Endpoints look fine, curl times out. See scenarios 05 and 06.
- `targetPort` is a name (for example `http`) that does not exist in the pod's `ports` list.

What `verify.sh` tests: the slice has 2 ready endpoints that equal the current `app=api` pod IPs, the slice port is 5678, the Deployment was not changed, and curl to `http://api` returns `api-ok`.

## Break it and redo

```bash
# Status: not run
./setup.sh      # re-applies the broken Service
./verify.sh     # FAIL
# start stopwatch, fix with one kubectl edit, stop at PASS
```

Extra break: add `readinessProbe` with a wrong path to a copy of the Deployment and watch endpoints appear with `ready: false`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the "target group has no healthy targets" ticket. In AWS you check that the target group's targets are registered (selector), that the health check port and traffic port match what the app listens on (targetPort), and then you curl the instance directly from inside the VPC to split app fault from load balancer fault. The EndpointSlice is the target group, `conditions.ready` is the health check status, and a mismatched selector is the same class of bug as an ECS service registering into the wrong target group ARN because a Terraform variable pointed at the old blue stack. Encode the check in your platform runbook: name resolves, targets registered, targets healthy, port matches.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
