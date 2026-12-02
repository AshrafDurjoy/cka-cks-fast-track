#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; echo "=== Functional ===" && python3 -c "import deployment_rollback as m; print(m.get_rollback_command('x',1))" | grep -q "undo" && echo "PASS"
