# 09. Gateway API: Gateway and HTTPRoute with path routing

Lab: kind-cka
Status: not run

## Scenario

`setup.sh` installs the Gateway API CRDs (standard channel `v1.2.1`) and NGINX Gateway Fabric `v1.6.1` (GatewayClass `nginx`), then creates Services `alpha` and `beta` (port 80, reply `alpha-ok` and `beta-ok`) and a `client` pod in `cka-net-09`.

Task, in `cka-net-09`:

1. Create Gateway `web-gw` using GatewayClass `nginx` with one HTTP listener named `http` on port 80 for hostname `gw.acme.local`, accepting routes from the same namespace only.
2. Create HTTPRoute `web-route` attached to `web-gw` for `gw.acme.local`: `/alpha` prefix to `alpha:80`, `/beta` prefix to `beta:80`.

Implementation choice: NGINX Gateway Fabric 1.x runs the control plane and the NGINX data plane in one Deployment in namespace `nginx-gateway`, fronted by Service `nginx-gateway`. Every Gateway you create is served by that Service, which makes in-cluster testing simple. The Service is type LoadBalancer; on kind without MetalLB (scenario 03) its external IP stays pending, which does not matter because tests use the ClusterIP.

## Solution

```bash
# Status: not run
kubectl apply -f - <<'YAML'
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: web-gw
  namespace: cka-net-09
spec:
  gatewayClassName: nginx
  listeners:
    - name: http
      protocol: HTTP
      port: 80
      hostname: gw.acme.local
      allowedRoutes:
        namespaces:
          from: Same
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web-route
  namespace: cka-net-09
spec:
  parentRefs:
    - name: web-gw
      sectionName: http
  hostnames:
    - gw.acme.local
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /alpha
      backendRefs:
        - name: alpha
          port: 80
    - matches:
        - path:
            type: PathPrefix
            value: /beta
      backendRefs:
        - name: beta
          port: 80
YAML
kubectl -n cka-net-09 get gateway,httproute
kubectl -n cka-net-09 exec client -- curl -s -H 'Host: gw.acme.local' http://nginx-gateway.nginx-gateway/alpha
```

There is no `kubectl create gateway` or `kubectl create httproute`. Copy from the Gateway API docs (gateway-api.sigs.k8s.io is on the CKA allowed list as part of the Kubernetes docs set; check the current list before the exam).

## Explanation

Role split, the main idea of Gateway API:

- `GatewayClass` (cluster scoped, owned by the platform team): which controller implements Gateways. `kubectl get gatewayclass` shows `nginx` with `ACCEPTED True`.
- `Gateway` (owned by cluster operators): where and how traffic enters, listeners with port, protocol, hostname, TLS.
- `HTTPRoute` (owned by app teams): what to do with requests, matches and backends.

Gateway fields:

- `gatewayClassName: nginx`: binds this Gateway to NGINX Gateway Fabric.
- `listeners[].name`: referenced by routes with `sectionName`.
- `protocol: HTTP`, `port: 80`: what the data plane listens for.
- `hostname`: the listener only accepts routes and requests for this host. A route whose `hostnames` do not intersect is not attached.
- `allowedRoutes.namespaces.from`: `Same` (default), `All`, or `Selector` with a label selector. This is the delegation control: which namespaces may attach routes.

HTTPRoute fields:

- `parentRefs`: the Gateway (and optionally listener via `sectionName`) to attach to. Add `namespace:` for a Gateway in another namespace.
- `hostnames`: Host header values to match.
- `rules[].matches[].path.type`: `PathPrefix` (element-wise prefix, like Ingress `Prefix`), `Exact`, or `RegularExpression` (extended support).
- `rules[].backendRefs`: Services and ports. `port` is the Service port. Cross-namespace backends need a `ReferenceGrant` in the target namespace.
- Requests that match no rule get 404.

Status is where you debug:

```bash
# Status: not run
kubectl -n cka-net-09 get gateway web-gw -o jsonpath='{.status.conditions[?(@.type=="Programmed")].status}{"\n"}'
kubectl -n cka-net-09 describe httproute web-route    # Parents: Accepted, ResolvedRefs
```

`Accepted=False` with reason `NotAllowedByListeners` means `allowedRoutes` or hostname mismatch. `ResolvedRefs=False` with `BackendNotFound` means a typo in a Service name.

What `verify.sh` tests: Gateway `Programmed=True`, HTTPRoute `Accepted=True` and `ResolvedRefs=True`, and real HTTP through the `nginx-gateway` Service: `/alpha` gives `alpha-ok`, `/beta/x` gives `beta-ok`, `/` gives 404.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-09 delete httproute web-route
kubectl -n cka-net-09 delete gateway web-gw
./verify.sh   # FAIL
```

Break variants: set the route hostname to `other.acme.local` and read the `Accepted` reason; set a backend to `alphaa` and read `ResolvedRefs`. Then time the clean redo.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Gateway API encodes the ownership model you already run in a landing zone. GatewayClass is the platform-provided load balancer product (like the network account owning the shared ALB pattern), Gateway is the listener the network or platform team controls (ports, certificates, which accounts may attach), and HTTPRoute is the listener rule an application team adds. `allowedRoutes` is the Kubernetes version of a RAM share or a VPC Lattice service network association policy: you decide which tenants may attach routes, rather than letting every team edit one shared Ingress. That split also fits Terraform ownership: the Gateway in the platform repo, routes in each workload repo, with no shared file both teams must edit.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
