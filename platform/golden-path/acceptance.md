# Acceptance and test map: B52 golden path

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Template shape, skeleton guardrails (8); renderer and Crossplane API (9) | `python3 platform/golden-path/tests/test_template.py` and `tests/test_render.py` | Build laptop | Pass |
| Integration | Render, parse every YAML file, both suites | `platform/golden-path/tests/integration.sh` | Build laptop | Pass |
| Functional | Rendered manifests pass a server-side dry run under Pod Security restricted (and Kyverno if installed) | `platform/golden-path/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Crossplane v2 turns a TeamSpace into namespace, quota and default deny | `platform/golden-path/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 50 full skeleton renders under 1 s | `tests/test_render.py` (performance test) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | the template and a service name | you render it | no `values.` placeholder is left and GitHub expressions survive | `tests/integration.sh` |
| 2 | the rendered `deploy/app.yaml` | you dry-run it on kind | it is accepted with no Pod Security warning | `tests/functional.sh` |
| 3 | a TeamSpace request | Crossplane reconciles it | `payments-dev` exists with quota 4 CPU and default deny | `tests/e2e.sh` |
| 4 | an interviewer asks "what is a golden path?" | you answer in 2 minutes | you name paved defaults, self-service, guardrails, and owner and cost labels for chargeback | spoken |
