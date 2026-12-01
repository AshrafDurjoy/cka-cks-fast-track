# Supply chain attestations: keyless signing, SBOM, SLSA provenance (backlog B49)

Lab: GitHub Actions (free for public repos; minutes for private ones) plus kind with Kyverno on the M1. Namespace `sec-att-01`.
Status: unit tests pass on the build laptop; the workflow, cosign checks and cluster tests are not run. cosign, syft and Kyverno field names are from memory, not checked.

## Scenario

2026 practice moved from "is it signed?" to "who built it, from what source, and what is inside?" (sweep cycles 3 and 16). `security/policy/verify-images.yaml` checks a key-based signature. Replace keys with CI identity (keyless), attach an SBOM and SLSA provenance, and refuse anything that cannot prove all three.

## Solution

```bash
python3 security/attestations/tests/test_policy.py
cp security/attestations/ci-sign-attest.yml .github/workflows/release.yml   # then push to main
IMAGE=ghcr.io/ashrafdurjoy/demo-web@sha256:<digest> security/attestations/tests/integration.sh
GOOD=ghcr.io/ashrafdurjoy/demo-web:<sha12> security/attestations/verify.sh
```

## Explanation

| Piece | What it proves | Where |
| --- | --- | --- |
| Keyless signature (Fulcio certificate, Rekor log) | This exact workflow on main signed this digest; no long-lived key to leak | `cosign sign` in the workflow; `keyless.subject` and `issuer` in the policy |
| SBOM (SPDX) attestation | What packages are inside, for vulnerability matching and licences | `syft` plus `cosign attest --type spdxjson` |
| SLSA provenance attestation | Which builder, repository, ref and commit produced it | `cosign attest --type slsaprovenance1`; policy condition on `runDetails.builder.id` |
| `mutateDigest` and `verifyDigest` | The pod runs the verified digest, not a tag that could move | Policy |
| VEX | Which reported CVEs do not apply, with a signed reason | `vex.md` |

Honest limit: the provenance here is written by the same workflow it describes. For SLSA build level 3, use a hardened, isolated builder such as the SLSA GitHub generator so the build cannot forge its own provenance (not built here).

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `tests/test_policy.py` (9) | Build laptop | Pass |
| Integration | `tests/integration.sh` (cosign verify, Kyverno CLI) | M1 with network | Not run |
| Functional | `verify.sh` (admit signed, deny unsigned) | M1 (kind plus Kyverno) | Not run |
| End to end | `tests/e2e.sh` | M1 | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `verify.sh` admission p95 under 2,000 ms | M1 | Not measured |

## Break it and redo

1. Change the policy subject to `@refs/heads/dev` and see the main-built image denied.
2. Push an image by hand from your laptop and watch admission fail: no workflow identity.
3. Move the policy to Kyverno's ImageValidatingPolicy type and compare.

## Cloud Foundation tie-back

Same idea as requiring that infrastructure changes come only from the pipeline role: trust is tied to the identity of the build system, and evidence travels with the artefact.

## Sources

- Sigstore cosign docs (keyless, attest, verify-attestation), Kyverno verify-images docs and the "verify image SLSA" policy, SLSA provenance v1 spec, SPDX, OpenVEX spec, Trivy VEX docs: seen as snippets in sweep cycles 3 and 16, not opened, not checked.
