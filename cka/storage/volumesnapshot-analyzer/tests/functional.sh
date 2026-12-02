#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 -c "import volumesnapshot_analyzer as m; print(m.is_ready({'status':{'readyToUse':True}}))" | grep -q True && echo "PASS"
