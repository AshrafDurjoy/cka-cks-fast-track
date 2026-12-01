#!/usr/bin/env bash
# Deletes the namespace and the CRD (which deletes every Backup object). Cluster scope. Status: not run.
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../../../lib/common.sh
source "$HERE/../../../lib/common.sh"
kc delete ns cka-ca-08 --ignore-not-found
kc delete crd backups.lab.example.com --ignore-not-found
