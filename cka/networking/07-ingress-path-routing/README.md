# 07. Ingress with path routing to two Services

Lab: kind-cka
Status: not run

Note: the community ingress-nginx controller used here was announced as retired on 11 Nov 2025 and its repository was archived in March 2026 (search snippets, pages not opened). This lab still teaches the Ingress API, which the exam covers, and a lab cluster that is deleted afterwards is not exposed. Do not copy this controller into a real cluster. For the move to Gateway API see `cka/networking/12-ingress-to-gateway/`.

## Scenario

`setup.sh` installs the ingress-nginx controller (pinned `controller-v1.12.1`, kind provider manifest) and creates, in namespace `cka-net-07`, Services `alpha` and `beta` (port 80, http-echo replying `alpha-ok` and `beta-ok`) and a `client` pod.

Task: create Ingress `shop` in `cka-net-07`, class `nginx`, host `shop.acme.local`:

- `/alpha` and anything below it goes to Service `alpha` port 80,
- `/beta` and anything below it goes to Service `beta` port 80.

Lab assumption: `labs/kind-config.yaml` labels the control plane `ingress-ready=true` and maps host port 8080 to container port 80 and 8443 to 443. The kind manifest runs the controller on that node with `hostPort` 80 and 443, so `http://localhost:8080` on the Mac reaches it.

## Solution

```bash
# Status: not run
kubectl -n cka-net-07 create ingress shop --class=nginx \
  --rule="shop.acme.local/alpha*=alpha:80" \
  --rule="shop.acme.local/beta*=beta:80"
kubectl -n cka-net-07 get ingress shop
curl -s -H 'Host: shop.acme.local' http://localhost:8080/alpha     # from the Mac
curl -s -H 'Host: shop.acme.local' http://localhost:8080/beta/x
```

Generated YAML (`--dry-run=client -o yaml`):

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
  namespace: cka-net-07
spec:
  ingressClassName: nginx
  rules:
    - host: shop.acme.local
      http:
        paths:
          - path: /alpha
            pathType: Prefix
            backend:
              service:
                name: alpha
                port:
                  number: 80
          - path: /beta
            pathType: Prefix
            backend:
              service:
                name: beta
                port:
                  number: 80
```

## Explanation

- An Ingress is only configuration. A controller (here ingress-nginx) watches Ingress objects and programs its proxy. No controller, no traffic, and the Ingress `ADDRESS` column stays empty.
- `ingressClassName: nginx`: picks the controller. `kubectl get ingressclass` lists them. If omitted, the class marked `ingressclass.kubernetes.io/is-default-class: "true"` is used; the kind manifest does not set a default, so leaving it out means nobody serves the Ingress.
- `--class=nginx`: sets `ingressClassName`.
- `--rule="host/path*=service:port"`: the trailing `*` makes `pathType: Prefix`. Without `*` you get `Exact`. Add `,tls=secret` to the rule for TLS (scenario 08).
- `host`: matched against the HTTP `Host` header. That is why curl sends `-H 'Host: shop.acme.local'`. No DNS record is needed for testing. Omit `host` to match all hosts.
- `pathType: Prefix`: matches by path element, so `/alpha` matches `/alpha` and `/alpha/x` but not `/alphabet`. `Exact` matches only the exact string. `ImplementationSpecific` leaves it to the controller.
- `backend.service.port.number`: the Service port, not the pod port. Use `port.name` for a named Service port.
- Requests that match no rule go to the controller's default backend, which returns 404.
- Why `controller-v1.12.1`: it includes the fixes for CVE-2025-1974 ("IngressNightmare", unauthenticated config injection through the admission webhook). Do not pin `v1.12.0` or older.

How to check:

```bash
# Status: not run
kubectl get ingressclass
kubectl -n ingress-nginx get pods -o wide            # controller on cka-control-plane
kubectl -n cka-net-07 describe ingress shop          # rules and backends with endpoints
kubectl -n ingress-nginx logs deploy/ingress-nginx-controller | tail
```

What `verify.sh` tests, from inside the cluster through the controller Service: `/alpha` and `/alpha/deep` return `alpha-ok`, `/beta` returns `beta-ok`, and `/` returns 404.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-07 delete ingress shop
./verify.sh   # FAIL
```

Break variants: remove `ingressClassName` (nothing serves it), or change `pathType` to `Exact` (then `/alpha/deep` fails). Time the redo with the imperative command only.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

An Ingress is an ALB listener rule set, and the controller is the AWS Load Balancer Controller that turns it into real rules. Host plus path routing to two Services is the same as one ALB with host-header and path-pattern conditions forwarding to two target groups, which is how a shared ingress account often fronts several workload accounts. `ingressClassName` is the decision about which load balancer owns a rule, like choosing the shared internet-facing ALB versus an internal one per account. The pinned controller version matters for the same reason you pin Terraform provider versions and patch ALB security policies: the ingress layer is internet-facing, and CVE-2025-1974 was a cluster takeover through it.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
