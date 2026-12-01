# 11. Named targetPort that does not exist

Lab: kind-cka
Status: not run

## Scenario

In `cka-ts-11`, pods are Running and Ready and the Service selector matches them, but `http://web` from pod `client` fails. Fix the Service, not the Deployment. Scenario 05 covered a numeric targetPort; this one uses a port name.

```bash
cka/troubleshooting/11-target-port/setup.sh
```

## Solution

```bash
kubectl -n cka-ts-11 get pods -l app=web                     # 2/2 Ready
kubectl -n cka-ts-11 describe svc web                        # TargetPort: http/TCP
kubectl -n cka-ts-11 get endpointslices -l kubernetes.io/service-name=web -o yaml | grep -A3 ports
kubectl -n cka-ts-11 get deploy web -o jsonpath='{.spec.template.spec.containers[0].ports}'   # name: web
kubectl -n cka-ts-11 patch svc web --type=json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":"web"}]'
kubectl -n cka-ts-11 exec client -- wget -qO- -T 3 http://web   # Welcome to nginx
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `containers[].ports[].name` | Gives a container port a name (`web`) | `get deploy -o jsonpath` |
| Service `targetPort: http` | Means "the container port named http". No pod has that name, so the EndpointSlice has addresses but no usable port | EndpointSlice `ports` is empty or missing |
| `targetPort` as a number | Bypasses names. Works, but breaks if the container port changes | Compare with scenario 05 |

Why names are worth it: if the image later moves nginx to 8080, you change the container port once and every Service that targets the name keeps working.

Fast check order for "pods fine, Service broken": selector (endpoints present?), then port (endpoint port matches what the app listens on?), then policy (NetworkPolicy, scenario 13).

## Break it and redo

```bash
cka/troubleshooting/11-target-port/reset.sh
cka/troubleshooting/11-target-port/setup.sh
cka/troubleshooting/11-target-port/verify.sh   # after your fix
```

Variant: fix it from the other side instead, renaming the container port to `http` in the Deployment, and watch the pods roll.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Like a security group rule that references a prefix list or a named port mapping that was renamed: the rule exists, it just points at nothing. Names make change safer, but only if everyone uses the same name. That is a naming-standard problem as much as a technical one.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
