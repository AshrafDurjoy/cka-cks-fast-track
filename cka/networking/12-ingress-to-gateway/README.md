# 12. Ingress-nginx to Gateway API

Status: unit and integration tested on fixture objects; the cluster scripts are not run. Facts marked "not checked" were not confirmed against an official source.

The community ingress-nginx controller was announced as retired on 11 November 2025 and its repository was archived in March 2026 (search snippets, pages not opened). It still serves traffic but gets no security patches. The Gateway API site recommends running a Gateway API controller next to ingress-nginx, testing there, then cutting over, and points to `ingress2gateway` as the starting tool (pages opened).

Gateway API splits what Ingress mixes: a **Gateway** (where traffic enters, the operator's job) and **HTTPRoute** (how it is routed, the developer's job).

## Files

| File | What it does |
| --- | --- |
| `ingress_audit.py` | Reads Ingress objects and sorts each ingress-nginx annotation: translatable, needs a policy, no equivalent (a blocker), unknown. Never prints values. Exit 1 when a blocker exists. |
| `converter.py` | Converts the simple subset to a Gateway and HTTPRoutes: host, path, backend, TLS listeners, a fixed rewrite, ssl-redirect. Skips what it cannot convert and says why. |
| `fake/ingresses.json` | A mixed fixture: TLS and redirect, a rewrite, a snippet, a canary, another controller. |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
kubectl get ingress -A -o json > ingresses.json
python3 cka/networking/12-ingress-to-gateway/ingress_audit.py ingresses.json
python3 cka/networking/12-ingress-to-gateway/converter.py --gateway-class <your class> ingresses.json > gateway.yaml
```

## The three groups

| Group | Meaning | Examples (the course's judgement, not checked) | What to do |
| --- | --- | --- | --- |
| translatable | has a Gateway API field | `ssl-redirect`, `rewrite-target`, canary weight | convert; check the redirect status code |
| policy | needs a gateway-specific policy or a newer feature | body size, timeouts, rate limits, CORS, source ranges, external auth | check what your gateway supports; the Gateway API site has guides for timeouts, retries and CORS |
| none | no equivalent | the snippet annotations | rewrite the behaviour with standard filters or a policy, or drop it |

## Limits

- It is a teaching tool for the simple subset. Use `ingress2gateway` for a real migration and compare.
- Canary Ingresses, regex paths, port names and cross-namespace TLS are skipped, not guessed.
- Gateway listeners are `allowedRoutes: Same`, so all converted objects share one namespace. Other namespaces need a ReferenceGrant, which is not generated.
- Labs 07 and 08 in this folder still install ingress-nginx to teach the Ingress API. Do not copy that controller into a real cluster.
