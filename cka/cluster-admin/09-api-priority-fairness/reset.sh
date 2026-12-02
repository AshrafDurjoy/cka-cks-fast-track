#!/usr/bin/env bash
# Removes the namespace and the two cluster-scoped APF objects. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
kc delete flowschema noisy --ignore-not-found
kc delete prioritylevelconfiguration noisy-low --ignore-not-found
kc delete ns cka-ca-09 --ignore-not-found
