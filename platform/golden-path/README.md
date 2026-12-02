# Golden path: Backstage template plus Crossplane team spaces

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes for steps 1 to 4 (kind, Python). Step 5 needs Backstage running locally; see docs/m1-free-path.md.
Namespace: each rendered service gets its own (`gp-orders` in the functional test, `payments-dev` from Crossplane).

## Why

Platform teams at AI labs and banks are judged on how fast a new service reaches production safely. A golden path makes the safe way the easy way: one form, and the repo arrives with security, cost labels, CI signing and GitOps already set.

## Steps

1. **Read the template.** `template.yaml` asks for name, team and cost centre, then runs `fetch:template`, `publish:github` and `catalog:register`. The `skeleton/` folder is what every new repo starts as.
2. **Render it locally.** `python3 render.py /tmp/out name=orders team=group:payments costCentre=cc-104`, then read `/tmp/out/deploy/app.yaml`: restricted Pod Security, quota, default deny, non-root read-only container, owner and cost labels.
3. **Prove the API server accepts it.** `tests/functional.sh` on kind (server-side dry run).
4. **Self-service team spaces.** Read `crossplane/xrd.yaml` and `composition.yaml`, then run `tests/e2e.sh`. Note the Cluster scope: in Crossplane v2 a namespaced composite can only compose inside its own namespace, so it cannot create one.
5. **Optional, Backstage.** Register `template.yaml` in a local Backstage (`npx @backstage/create-app`) and click through Create. Not needed for interviews.
6. **Explain it.** Do acceptance item 4 out loud: paved defaults, self-service, guardrails, chargeback labels, and what you would measure (time to first deploy, percent of services on the path).

## Cloud Foundation tie-back

Account vending in a landing zone is the same idea one level up: a request form, a baseline applied by code, and an owner and cost tag on everything. Say that in interviews: you already ran a golden path for accounts, this is the same pattern for services.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- Backstage software templates docs (backstage.io, writing templates and built-in actions): snippets in sweep cycle 24, not opened.
- Crossplane v2 docs (docs.crossplane.io, what's new, XRDs, function patch and transform): snippets in sweep cycle 25, not opened. Field names and chart and package versions not checked.
