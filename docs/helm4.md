# Helm 4: what changes for this repo

Status: the checker ran offline on this repo. No command was run against Helm 4 (Helm v3.17.3 is what the build Mac has). Facts come from a migration guide that was opened (computingforgeeks, updated 2026-11-30) and from search snippets. The Helm project's own release notes were not opened.

## Dates (from the guide)

| Date | What |
| --- | --- |
| November 2025 | Helm 4 released |
| 9 September 2026 | last Helm 3 feature release, end of bug fixes |
| 10 February 2027 | end of Helm 3 security fixes |

An older plan (security fixes to 11 November 2026) was replaced in June 2026, per the guide. Check the Helm project page before you plan around a date.

## What changes (guide, opened)

| Area | Helm 3 | Helm 4 |
| --- | --- | --- |
| Apply method | client-side three-way merge | server-side apply for new releases; existing releases keep client-side |
| `--wait` | older readiness checks | `watcher` strategy (kstatus) |
| `--atomic`, `--force` | current flags | deprecated; use `--rollback-on-failure` and `--force-replace` |
| `helm version --client`, `repo add --no-update` | accepted | removed |
| `helm status --show-resources`, `--show-desc` | opt in | always shown, flags removed |
| OCI over plain HTTP | silent fallback | needs `--plain-http` |
| Post-renderers | path to an executable | name of a plugin |
| `helm registry login` | accepts a URL | domain name only (snippet) |

Charts with `apiVersion: v2` and existing releases keep working (guide).

## What the checker found here (real run, 2026-12-01)

`python3 tools/helm4_check.py .` over this repo: 0 errors, 0 warnings, 12 info. All 12 are `--wait` in install scripts (kserve, cilium-hubble, observability, otel, GPU installs, golden path, predictive scaling). No script uses a renamed or removed flag.

The info lines matter on your Mac: the wait strategy changes how long a deploy takes and when it fails. After you move to Helm 4, run each install once and compare the time with the old `--timeout`.

## Try it on your own Mac (not run)

```bash
python3 tools/helm4_check.py .                 # find what to change
brew install helm                              # check which major version you get before you rely on it
helm version --short
make lab-up && bash observability/install.sh   # one install, watch the wait time
```

## Limits

- Text patterns only. A flag set through a variable, a Makefile macro or a CI template is not seen.
- Server-side apply changes who owns fields on live objects. The checker cannot see that. Read the guide's section on it before you upgrade an operator or an autoscaled workload.
