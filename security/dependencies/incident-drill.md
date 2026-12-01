# Incident drill: a poisoned package reached a build host

Status: not run. A 30-minute tabletop. Based on the 2026 pattern (sweep 69): a malicious version of a
popular package runs at install time on a developer laptop or CI runner and steals what it can reach.

## Timeline you are given

- 09:10 a new version of a dependency is published.
- 09:40 a CI job installs it with install scripts on; the job has a cluster deploy credential.
- 11:30 the registry pulls the version and an advisory names it.

## What to do, in order

1. **Scope.** Which hosts installed it between 09:10 and 11:30? CI logs and lockfile diffs answer this; laptops through the endpoint tool.
2. **Contain.** Revoke what those hosts could reach: CI tokens, cloud keys, kubeconfigs, registry publish tokens. Short-lived OIDC credentials limit this to minutes; long-lived secrets make it everything.
3. **Check for persistence.** Reported campaigns planted systemd services and reverse tunnels on hosts; rebuild CI runners from images instead of cleaning them.
4. **Check the cluster.** Audit log for actions by the CI identity in the window; new RoleBindings, DaemonSets, images from unknown registries (admission policy from B49 should have blocked unsigned images).
5. **Fix the cause.** Turn on what `check_deps.py` checks: hashes, ignore-scripts, a release-age gate, OIDC only.
6. **Write it up.** Blameless review: which control would have stopped it, and when it goes in.

## Questions to answer out loud

- Why does a 3 to 7 day age gate stop most of these? (Most malicious versions are pulled within hours.)
- What does it not stop? (A long-lived compromise of a trusted maintainer; your own registry being poisoned.)
- Why rebuild rather than clean a runner?

## Sources

- 2026 incident reports: axios, kube-health-tools (Panther), LiteLLM, agent-framework (snippets, sweep 69); dependency cooldown guides (snippets, sweep 73). Not opened.
