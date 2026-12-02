#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 -c "import storageclass_analyzer as m; print(m.get_reclaim_policy({'reclaimPolicy':'Retain'}))" | grep -q Retain && echo "PASS"
