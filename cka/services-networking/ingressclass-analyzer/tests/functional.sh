#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")/.."; python3 -c "import ingressclass_analyzer as m; print(m.is_default_ingressclass({'metadata':{'annotations':{'ingressclass.kubernetes.io/is-default-class':'true'}}}))" | grep -q True && echo "PASS"
