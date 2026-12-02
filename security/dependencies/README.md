# Dependency and CI-host defence

Status: tested on the build laptop (unit, integration, functional, end to end and performance).
Free on M1: yes (Python 3 only).

## Why

In 2026 attackers poisoned popular npm and PyPI packages (axios, LiteLLM twice, a fake kube-health-tools, Microsoft's agent-framework) and stole credentials from the laptops and CI runners that installed them (sweep 69). Image signing (B49) does not help when the build host itself is compromised. Banks and labs ask how you stop this.

## Steps

1. **Run the checker.** `python3 security/dependencies/check_deps.py <repo>`. It fails on unhashed Python requirements, npm without a lockfile, install scripts on, no release-age gate, a uv project without `exclude-newer`, and CI that uses cloud CLIs or secrets without OIDC or reads a long-lived kubeconfig or key.
2. **Hash-pin Python.** `pip-compile --generate-hashes` (or `uv pip compile --generate-hashes`), then install with `pip install --require-hashes -r requirements.txt`.
3. **Lock and gate npm.** Commit the lockfile; in `.npmrc` set `ignore-scripts=true` and a minimum release age (the checker reads `min-release-age` in days; check the exact key for your npm, pnpm or Yarn version: pnpm uses `minimumReleaseAge` in minutes).
4. **Gate uv.** `exclude-newer` in `[tool.uv]` to a date a few days back, moved forward on a schedule.
5. **CI with OIDC.** `permissions: id-token: write` and the cloud's OIDC login; no kubeconfig or cloud key in repository secrets.
6. **Drill.** Run `incident-drill.md` as a tabletop.

## Cloud Foundation tie-back

Same as removing long-lived IAM user keys in a landing zone: pipelines assume roles through OIDC for minutes, an SCP blocks access-key creation, and a scheduled check reports anything left. Here the check is `check_deps.py` in CI.

## Tests

See `acceptance.md`. Run everything with `security/dependencies/tests/checks.sh`.

## Sources

- 2026 supply chain incidents (snippets, sweep 69); minimum release age across npm, pnpm, Yarn, Bun, pip and uv, pnpm minimumReleaseAge in minutes, Dependabot's 3-day default cooldown (snippets, sweep 73). Not opened.
- The npm `.npmrc` age-gate key, uv `exclude-newer` duration syntax: not checked.
