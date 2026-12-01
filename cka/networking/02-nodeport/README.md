# 02. NodePort Service

Lab: kind-cka
Status: not run

## Scenario

Namespace `cka-net-02` runs Deployment `echo` (`hashicorp/http-echo:1.0.0`, listens on 5678, replies `nodeport-ok`). A test team needs to reach it on every node at a fixed port.

Task: create a Service `echo-np` of type NodePort, port 80, target port 5678, node port 30080. It must answer on the InternalIP of every node, including nodes that do not run an `echo` pod.

## Solution

```bash
# Status: not run
NS=cka-net-02
kubectl -n $NS expose deployment echo --name echo-np --type NodePort \
  --port 80 --target-port 5678 --dry-run=client -o yaml > echo-np.yaml
# add nodePort: 30080 under spec.ports[0], then:
kubectl apply -f echo-np.yaml
# or patch after creating:
kubectl -n $NS patch svc echo-np --type json \
  -p '[{"op":"replace","path":"/spec/ports/0/nodePort","value":30080}]'
kubectl -n $NS get svc echo-np
kubectl get nodes -o wide
kubectl -n $NS exec client -- curl -s -m 5 http://<node-internal-ip>:30080
```

Final YAML:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: echo-np
  namespace: cka-net-02
spec:
  type: NodePort
  selector:
    app: echo
  ports:
    - port: 80
      targetPort: 5678
      nodePort: 30080
      protocol: TCP
```

## Explanation

- `type: NodePort`: everything a ClusterIP does, plus kube-proxy opens the same port on every node's IP and forwards to the Service.
- `port: 80`: still the ClusterIP port. NodePort Services keep a ClusterIP.
- `targetPort: 5678`: the container port. http-echo listens on 5678 by default (`-listen=:5678`).
- `nodePort: 30080`: must be inside the API server's `--service-node-port-range`, default `30000-32767`. If you omit it, a random free port is allocated. If another Service already owns it, the API rejects the request with `provided port is already allocated`.
- `--type NodePort` on `kubectl expose` sets `spec.type`. `expose` has no `--node-port` flag, so either edit the YAML or patch.
- `kubectl create service nodeport echo-np --tcp=80:5678 --node-port=30080` does have `--node-port`, but it sets the selector to `app=echo-np`. Edit the selector to `app: echo` afterwards. Know both, pick whichever needs fewer edits.
- `externalTrafficPolicy`: default `Cluster`. Traffic to any node is forwarded to any ready pod, even on another node, and the client source IP is SNATed. Set `Local` to keep the client IP, but then nodes without a pod drop the traffic. `verify.sh` hits every node, so `Cluster` is required here.

How to check:

```bash
# Status: not run
kubectl -n cka-net-02 get svc echo-np -o jsonpath='{.spec.ports[0].nodePort}{"\n"}'
kubectl -n cka-net-02 get pods -o wide          # which nodes run echo
kubectl get nodes -o custom-columns=NAME:.metadata.name,IP:.status.addresses[0].address
```

From your laptop: kind nodes are containers. `labs/kind-config.yaml` only maps ports 80 and 443 on the control plane, so 30080 is not on `localhost`. Test from a pod (as `verify.sh` does) or with `docker exec cka-worker curl -s localhost:30080`. To expose it on the Mac, add an `extraPortMappings` entry for `containerPort: 30080` and recreate the cluster.

What `verify.sh` tests: Service type, nodePort 30080, and an HTTP request to port 30080 on the InternalIP of every node returns `nodeport-ok`.

## Break it and redo

```bash
# Status: not run
kubectl -n cka-net-02 delete svc echo-np
./verify.sh    # FAIL
# start stopwatch, redo, stop at PASS
```

Variant: set `externalTrafficPolicy: Local` and scale `echo` to 1. Run `verify.sh` and see which node fails. Explain why.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A NodePort is the pattern an NLB uses with `instance` target type: the load balancer sends to the same port on every EC2 instance in the target group, and something on the instance (here kube-proxy) forwards to the right process. `externalTrafficPolicy: Cluster` versus `Local` is the same trade as cross-zone load balancing plus SNAT versus preserving client IP for security group and WAF rules. The node port range is also a guardrail question: if your platform team publishes a security group module for worker nodes, it must open `30000-32767` from the load balancer subnets only, never `0.0.0.0/0`, or every NodePort becomes internet-facing the moment a developer creates one. Treat that range like a port range in an SCP-backed network baseline.

## Sources

- Kubernetes docs pages on Services, EndpointSlices, NetworkPolicy, Ingress, Gateway API and DNS (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
