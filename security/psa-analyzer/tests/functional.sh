#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 -c "import psa_analyzer as m; print('restricted' in m.PSA_LEVELS)" | grep -q "True" && echo "PASS"
