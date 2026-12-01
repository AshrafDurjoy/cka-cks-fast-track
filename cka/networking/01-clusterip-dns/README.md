# 01. ClusterIP Service and DNS name resolution

Lab: kind-cka
Status: not run

## Scenario

Namespace `cka-net-01` has a Deployment `web` (2 replicas of `nginx:1.27.3`) and a pod `client` (`busybox:1.36.1`). Nothing can reach `web` by name.

Task:

1. Expose Deployment `web` as a ClusterIP Service called `web` on port 80, target port 80.
2. From pod `client`, resolve `web.cka-net-01.svc.cluster.local` and fetch the nginx welcome page using the short name `web`.

Run `./setup.sh`, solve, then `./verify.sh`.

## Solution

```bash
# Status: not run
NS=cka-net-01
kubectl -n $NS expose deployment web --name web --port 80 --target-port 80
kubectl -n $NS get svc web -o wide
kubectl -n $NS get endpointslices -l kubernetes.io/service-name=web
kubectl -n $NS exec client -- nslookup web.cka-net-01.svc.cluster.local
kubectl -n $NS exec client -- wget -qO- -T 5 http://web
```

Exam-speed YAML first, then apply:

```bash
# Status: not run
kubectl -n cka-net-01 expose deployment web --port 80 --target-port 80 --dry-run=client -o yaml > web-svc.yaml
kubectl apply -f web-svc.yaml
```

The YAML it produces:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
  namespace: cka-net-01
spec:
  type: ClusterIP
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
      protocol: TCP
```

## Explanation

`kubectl expose deployment web` reads the Deployment's `spec.selector.matchLabels` (`app: web`) and copies it into the Service selector. That is why `expose` is safer than `kubectl create service clusterip web --tcp=80:80`: `create service` sets the selector to `app=<service-name>`, which only works if the names happen to match.

Fields and flags:

- `--name web`: the Service name. It becomes the DNS label. Without it, `expose` reuses the Deployment name.
- `--port 80`: `spec.ports[].port`, the port clients use on the Service IP.
- `--target-port 80`: `spec.ports[].targetPort`, the container port traffic is sent to. It can be a number or a named port from the pod spec.
- `type: ClusterIP`: the default. Allocates a virtual IP from the service CIDR, reachable only inside the cluster. kube-proxy (iptables or nftables mode on kind) programs rules on every node that DNAT the ClusterIP to a ready pod IP.
- `selector`: label query. The EndpointSlice controller watches pods matching it and writes their IPs into EndpointSlices labelled `kubernetes.io/service-name=web`.
- `protocol: TCP`: the default. UDP and SCTP are the alternatives.

DNS:

- CoreDNS creates an A record `<svc>.<ns>.svc.cluster.local` pointing at the ClusterIP.
- The pod's `/etc/resolv.conf` has `search cka-net-01.svc.cluster.local svc.cluster.local cluster.local` and `ndots:5`. That is why the short name `web` works from the same namespace, and `web.cka-net-01` works from any namespace.
- `nameserver` in that file is the ClusterIP of the `kube-dns` Service in `kube-system`.

How to check:

```bash
# Status: not run
kubectl -n cka-net-01 exec client -- cat /etc/resolv.conf
kubectl -n kube-system get svc kube-dns
kubectl -n cka-net-01 get svc web -o jsonpath='{.spec.clusterIP}{"\n"}'
kubectl -n cka-net-01 get endpointslices -l kubernetes.io/service-name=web -o wide
```

`busybox` `nslookup` is minimal. If it misbehaves with search domains, always use the full name. For richer output use the `jessie-dnsutils` image (see scenario 11).

What `verify.sh` tests: the Service is type ClusterIP with endpoints, the FQDN resolves to the ClusterIP from inside `client`, and an HTTP GET to `http://web` returns the nginx page.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-01 delete svc web
./verify.sh            # FAIL
# start stopwatch, redo the Solution, stop when ./verify.sh prints PASS
```

Harder variant: create the Service with `kubectl create service clusterip web --tcp=80:80`, see the endpoints are empty (selector `app=web` matches here by luck, so rename the Service to `frontend` and watch it break), then fix the selector with `kubectl edit`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A ClusterIP plus its CoreDNS name is the in-cluster version of an internal NLB fronted by a Route 53 private hosted zone record. In a landing zone you publish `api.acme-shared.internal` in a private hosted zone associated with the spoke VPCs, and consumers never hard-code the NLB IPs. Here the "hosted zone" is `cluster.local`, the "association" is the pod's `resolv.conf` search list, and the "target group" is the EndpointSlice that the controller keeps in sync with pod health, the way an NLB target group tracks ECS tasks. When you debug "the service is up but nothing connects", run the same three checks you would in AWS: does the name resolve (Route 53 / CoreDNS), does the target group have healthy targets (EndpointSlice), does the port match (listener port vs targetPort).

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
