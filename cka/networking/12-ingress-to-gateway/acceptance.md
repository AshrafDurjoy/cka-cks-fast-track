# Acceptance and test map: B81 ingress-nginx to Gateway API

Status: unit, integration and performance run on the build laptop. The functional test (a server side dry run of the converted objects against the real Gateway API CRDs) and the end to end test need the M1. No converted object was applied anywhere.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Annotation groups, class detection, audit, report (21); host, path, TLS, rewrite, redirect, skips, YAML (22) | `python3 cka/networking/12-ingress-to-gateway/tests/test_ingress_audit.py`, `test_converter.py` | Build laptop | Pass |
| Integration | Mixed fixture through both command lines, expected objects, no leaked values, bad arguments and empty input refused | `cka/networking/12-ingress-to-gateway/tests/integration.sh` | Build laptop | Pass |
| Functional | Install the standard Gateway API CRDs on kind, server side dry run of the converted Gateway and HTTPRoutes | `cka/networking/12-ingress-to-gateway/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster check, integration, functional | `cka/networking/12-ingress-to-gateway/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 5,000 Ingresses audited and 2,000 converted, each in under 1 s (fake data) | `test_ingress_audit.py`, `test_converter.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | an Ingress with a `configuration-snippet` | you run the audit | it is a BLOCKER, the output says why, and the value is not printed | `python3 cka/networking/12-ingress-to-gateway/ingress_audit.py cka/networking/12-ingress-to-gateway/fake/ingresses.json` |
| 2 | an Ingress with TLS and `ssl-redirect` | you run the converter | you get a Gateway with an HTTPS listener, a route on that listener and a second route that redirects http to https | `python3 cka/networking/12-ingress-to-gateway/converter.py --gateway-class envoy cka/networking/12-ingress-to-gateway/fake/ingresses.json` |
| 3 | a canary Ingress | you run the converter | it is skipped with a pointer to the weights lab | same |
| 4 | an interviewer asks "ingress-nginx is retired, what is your plan?" | you answer in 3 minutes | audit annotations, run Gateway API next to ingress-nginx (the Gateway API site recommends this), convert with ingress2gateway, handle policy items per implementation, snippets get rewritten or dropped, cut over by DNS | spoken |
| 5 | an interviewer asks "what is the difference between Ingress and Gateway API?" | you answer in 2 minutes | Gateway for the operator (where traffic enters), HTTPRoute for the developer (how it is routed), more native features, less annotation sprawl | spoken |

Checked against pages opened (gateway-api.sigs.k8s.io): the redirect and rewrite guide for the filter field names, and the ingress-nginx welcome guide, which says to run a Gateway API controller alongside ingress-nginx, that ingress2gateway converts Ingress to Gateway and HTTPRoute, and that a CORS filter, TLSRoute and ListenerSet were being graduated.

Not checked: the retirement dates (search snippets), which annotation belongs in which group (the course's judgement), listener `tls.mode` and `certificateRefs` (the functional test would check these), the 301 versus 308 redirect code, and ingress-nginx defaults with TLS.
