# Platform metrics: DORA four keys and golden-path adoption

Status: tested on the build laptop (unit, integration, functional, end to end and performance).
Free on M1: yes (git and Python 3 only).

## Why

Platform teams must prove value or lose budget. DORA's four keys (deploy frequency, lead time, change failure rate, time to restore) take 6 to 12 months to move, so adoption of the golden path is the number to show in the meantime (sweep 68). Staff-level platform roles expect you to measure your platform, not describe it.

## Steps

1. **Tag deploys.** Each release gets an annotated tag `deploy-<service>-<n>` on the commit it shipped.
2. **Collect.** `python3 from_git.py <repo> > events.json`.
3. **Add incidents.** A JSON list of `{start, end, deploy_sha}` linking each incident to the deploy that caused it.
4. **Report.** `python3 weekly.py events.json incidents.json catalog.json --days 7`. `catalog.json` is the Backstage component list (B52 tags golden-path components).
5. **Dashboard.** `python3 weekly.py --dashboard > dashboard.json`, commit it, and provision it (Git Sync or a provisioning path). Feed the panels from recording rules named `platform:*`.
6. **Explain.** Acceptance item 3 out loud.

## Cloud Foundation tie-back

Same as measuring an account-vending service: time from request to a ready account (lead time), vends per week, failed vends, time to fix a broken baseline, and share of accounts on the current baseline (adoption).

## Tests

See `acceptance.md` for the six-level map. Run everything with `platform/metrics/tests/checks.sh`.

## Sources

- Platform engineering metrics and DORA guidance (snippets, sweep 68); Grafana dashboards as code and provisioning (snippets, sweep 71).
- DORA band thresholds are a teaching summary, not checked against the DORA report; Grafana panel fields not checked.
