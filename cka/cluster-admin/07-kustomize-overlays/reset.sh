#!/usr/bin/env bash
# Deletes the namespace and your work/ overlay. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
kc delete ns cka-ca-07 --ignore-not-found
rm -f "$HERE/work/overlays/prod/kustomization.yaml" "$HERE/work/overlays/prod/memory.yaml"
