# Acceptance: B49 supply chain attestations

Status: not run. Ashraf ticks each line.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | the policy and workflow files | they are checked | keyless identity is pinned to the release workflow on main, both SBOM and provenance are required, actions are pinned, signing is by digest | `python3 security/attestations/tests/test_policy.py` | |
| 2 | the release workflow copied to `.github/workflows/release.yml` | it runs on main | the image has a signature, an SPDX SBOM and SLSA provenance | `security/attestations/tests/integration.sh` (cosign verify) | |
| 3 | Kyverno on kind with the policy | the released image is run in sec-att-01 | it is admitted and pinned to its digest | `security/attestations/verify.sh` | |
| 4 | the same cluster | an image without attestations is run | it is denied with a message naming the missing attestation | `verify.sh` | |
| 5 | 20 dry-run admissions | they are timed | p95 is under 2,000 ms | `verify.sh` (prints p95) | |
| 6 | a CVE that does not affect the image | an engineer writes a VEX statement | Trivy with `--vex` stops failing on it, and the statement names a reviewer and reason | `security/attestations/vex.md` steps | |
