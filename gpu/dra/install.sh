#!/usr/bin/env bash
# Install a DRA driver that needs no GPU, so DRA can be practised on the M1. Status: not run.
# Follow the Kubernetes tutorial "Install Drivers and Allocate Devices with DRA" (found in sweep cycle 13,
# not opened) for the exact chart; set CHART and VERSION from it. NVIDIA's "Mokka" test driver is another
# hardware-free option (snippet). Neither chart location nor arm64 images are checked.
set -euo pipefail
CHART="${CHART:-oci://registry.k8s.io/dra-example-driver/charts/dra-example-driver}"
VERSION="${VERSION:?set VERSION to the chart version from the tutorial}"
k() { kubectl --context "${KUBE_CONTEXT:-kind-cka}" "$@"; }

k api-resources --api-group=resource.k8s.io | grep -q resourceclaims \
  || { echo "this cluster does not serve resource.k8s.io; use Kubernetes v1.34 or later" >&2; exit 1; }
helm --kube-context "${KUBE_CONTEXT:-kind-cka}" upgrade --install dra-example-driver "$CHART" \
  --version "$VERSION" --namespace dra-example-driver --create-namespace --wait
k get deviceclasses
k get resourceslices -o wide
