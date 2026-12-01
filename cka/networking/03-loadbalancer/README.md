# 03. LoadBalancer Service with MetalLB

Lab: kind-cka
Status: not run

## Scenario

Namespace `cka-net-03` runs Deployment `shop` (`hashicorp/http-echo:1.0.0`, replies `lb-ok` on 5678). The business wants a stable external IP.

Task: create Service `shop-lb` of type LoadBalancer, port 80, target port 5678. It must get an `EXTERNAL-IP` and answer HTTP on that IP.

`setup.sh` installs MetalLB so kind can hand out LoadBalancer IPs.

## Solution

```bash
# Status: not run
NS=cka-net-03
kubectl -n $NS expose deployment shop --name shop-lb --type LoadBalancer --port 80 --target-port 5678
kubectl -n $NS get svc shop-lb -w          # wait for EXTERNAL-IP
LBIP=$(kubectl -n $NS get svc shop-lb -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
kubectl -n $NS exec client -- curl -s -m 5 http://$LBIP
```

YAML:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: shop-lb
  namespace: cka-net-03
spec:
  type: LoadBalancer
  selector:
    app: shop
  ports:
    - port: 80
      targetPort: 5678
```

## Explanation

Why MetalLB and not cloud-provider-kind: both work with kind. cloud-provider-kind runs as a process or container on the host and needs the Docker socket, which adds one more moving part outside the cluster on a Colima laptop. MetalLB runs entirely inside the cluster, installs with one pinned manifest (`v0.14.9`), and is removed with `kubectl delete`. That keeps `setup.sh` and `reset.sh` self-contained. MetalLB in L2 mode answers ARP for the assigned IP from one node, so the IP must come from the subnet the nodes sit on: the Docker network `kind`. `setup.sh` reads that subnet with `docker network inspect kind` and uses `x.y.255.200-x.y.255.250`. Override with `LB_RANGE=172.18.255.200-172.18.255.250 ./setup.sh` if your network differs.

Fields and flags:

- `type: LoadBalancer`: a NodePort Service plus a request to a load balancer implementation to allocate an external address. Without an implementation (plain kind), `EXTERNAL-IP` stays `<pending>` forever. That is the most common exam trap: pending is not a Kubernetes error, it means nothing is fulfilling the request.
- `status.loadBalancer.ingress[0].ip`: written by the implementation (MetalLB controller) once allocated.
- `--port 80 --target-port 5678`: same meaning as ClusterIP.
- A LoadBalancer Service also gets a ClusterIP and a nodePort (unless `allocateLoadBalancerNodePorts: false`). Check with `kubectl get svc shop-lb -o yaml`.
- `loadBalancerClass`: optional. Picks which implementation handles the Service if several exist. Leave empty for the default.
- MetalLB objects: `IPAddressPool` (which IPs it may hand out) and `L2Advertisement` (announce them with ARP). Both are in `metallb-system`.

How to check:

```bash
# Status: not run
kubectl -n metallb-system get pods
kubectl -n metallb-system get ipaddresspools,l2advertisements
kubectl -n cka-net-03 describe svc shop-lb     # Events show "IPAllocated" from metallb
```

Reaching it from the Mac: with Colima the `kind` Docker network lives inside the Colima VM, so the LB IP is usually not routable from macOS. Test from a pod (as `verify.sh` does) or from a node with `docker exec cka-worker curl -s http://<LBIP>`.

What `verify.sh` tests: type LoadBalancer, an external IP is assigned, and HTTP to that IP from inside the cluster returns `lb-ok`.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-03 delete svc shop-lb
kubectl -n metallb-system delete l2advertisement kind-l2   # IP is allocated but not announced
# recreate the service, see it gets an IP but curl hangs, then fix
./setup.sh   # restores the L2Advertisement
```

Then time a clean redo of the Solution.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

On EKS this Service would make the AWS Load Balancer Controller create an NLB, and the IP pool question becomes subnet tagging (`kubernetes.io/role/elb` on public subnets, `kubernetes.io/role/internal-elb` on private ones) in your VPC vending module. The MetalLB `IPAddressPool` is the same decision as reserving a CIDR slice in IPAM for load balancers so nothing else in the account takes those addresses. `<pending>` maps directly to the EKS failure mode where the controller is missing, lacks IAM permissions, or cannot find tagged subnets. A good guardrail mirrors this: deny `type: LoadBalancer` without an `internal` annotation in workload accounts through policy, the way an SCP denies `ec2:CreateInternetGateway` outside the network account.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
