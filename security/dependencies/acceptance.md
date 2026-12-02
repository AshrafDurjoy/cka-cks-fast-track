# Acceptance and test map: B72 dependency and CI-host defence

Status: every level except acceptance runs on the build laptop.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Each rule, good repo, empty repo, kind-only CI (8) | `python3 security/dependencies/tests/test_check_deps.py` | Build laptop | Pass |
| Integration | CLI on good and bad fixture repos (exit codes, messages) | `security/dependencies/tests/checks.sh` | Build laptop | Pass |
| Functional | All 7 rules fire on the bad fixture | same script | Build laptop | Pass |
| End to end | This repository passes its own checker | same script | Build laptop | Pass |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 2,000 requirement lines checked under 1 s | `test_check_deps.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a repo with plain `pkg==1.0` lines | the checker runs in CI | it fails and names each unhashed package | `check_deps.py` |
| 2 | a workflow echoing a kubeconfig secret | the checker runs | it names the secret and asks for OIDC | `check_deps.py` |
| 3 | the tabletop in `incident-drill.md` | you run it in 30 minutes | scope, contain, persistence, cluster audit, fix, write-up, in that order | spoken |
| 4 | an interviewer asks "how would you stop the next axios?" | you answer in 3 minutes | hashes and lockfiles, no install scripts, a release-age gate, OIDC-only CI, rebuild runners, signed images at admission | spoken |
