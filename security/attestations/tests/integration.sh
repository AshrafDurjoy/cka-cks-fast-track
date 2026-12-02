#!/usr/bin/env bash
# Integration test: cosign checks a real image's signature and both attestations against the expected
# workflow identity, then the Kyverno CLI applies the policy to a pod using that image. Needs network,
# cosign and kyverno CLIs, and an image already released by ci-sign-attest.yml. Status: not run.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${IMAGE:?set IMAGE to ghcr.io/ashrafdurjoy/demo-web@sha256:...}"
ID="https://github.com/AshrafDurjoy/cka-cks-fast-track/.github/workflows/release.yml@refs/heads/main"
ISS="https://token.actions.githubusercontent.com"
fail() { echo "FAIL: $*" >&2; exit 1; }

cosign verify --certificate-identity "$ID" --certificate-oidc-issuer "$ISS" "$IMAGE" >/dev/null \
  || fail "signature does not match the release workflow identity"
cosign verify-attestation --type spdxjson --certificate-identity "$ID" --certificate-oidc-issuer "$ISS" "$IMAGE" >/dev/null \
  || fail "no valid SPDX SBOM attestation"
cosign verify-attestation --type slsaprovenance1 --certificate-identity "$ID" --certificate-oidc-issuer "$ISS" "$IMAGE" >/dev/null \
  || fail "no valid SLSA provenance attestation"
kubectl run probe --image="$IMAGE" -n sec-att-01 --dry-run=client -o yaml > "$HERE/.pod.yaml"
kyverno apply "$HERE/require-attestations.yaml" --resource "$HERE/.pod.yaml" | grep -q "pass: 1" \
  || fail "kyverno CLI did not pass the pod"
rm -f "$HERE/.pod.yaml"
echo "PASS: signature, SBOM and provenance verify; the policy passes the pod"
