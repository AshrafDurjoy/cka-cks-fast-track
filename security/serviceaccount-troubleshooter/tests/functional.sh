#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 -c "import sa_troubleshooter as m; print(m.get_default_sa())" | grep -q "default" && echo "PASS"
