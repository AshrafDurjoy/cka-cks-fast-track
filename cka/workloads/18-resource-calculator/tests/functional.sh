#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 -c "import resource_calculator as m; print(m.parse_cpu('500m'))" | grep -q 500 && echo "PASS"
