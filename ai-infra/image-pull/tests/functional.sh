#!/usr/bin/env bash
# Functional for B87 on the M1: calibrate the model against a real pull. You give an image and the manifest of its linux/arm64 variant
# (saved with `crane manifest` or `docker manifest inspect`, one platform, not an index). The script removes the image from the local
# Docker store, times a real `docker pull`, and prints the model's number next to it. A factor of 3 either way means the profile does
# not match this machine, so fix the rates before you trust any estimate. Status: not run.
#   IMAGE=python:3.12-slim MANIFEST=./python-slim-arm64.json ai-infra/image-pull/tests/functional.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${IMAGE:?set IMAGE, for example python:3.12-slim}"
MANIFEST="${MANIFEST:?set MANIFEST to the saved single-platform manifest of that image}"
BW="${BANDWIDTH_MBPS:-125}"; STREAM="${STREAM_MBPS:-60}"; UNPACK="${UNPACK_MBPS:-40}"; CONC="${CONCURRENCY:-3}"
fail() { echo "FAIL: $1" >&2; exit 1; }
command -v docker >/dev/null 2>&1 || fail "docker (Colima) is not running"
docker image rm "$IMAGE" >/dev/null 2>&1 || true
start="$(python3 -c 'import time; print(time.time())')"
docker pull --quiet "$IMAGE" >/dev/null || fail "docker pull failed"
real="$(python3 -c "import time; print(round(time.time() - $start, 1))")"
model="$(python3 - "$HERE" "$MANIFEST" "$BW" "$STREAM" "$UNPACK" "$CONC" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import image_pull as ip
layers = ip.parse_manifest(open(sys.argv[2]).read())
bw, stream, unpack, conc = map(float, sys.argv[3:7])
print(round(ip.eager_seconds(layers, bandwidth_mbps=bw, stream_mbps=stream, concurrency=int(conc), unpack_mbps=unpack, rtt_s=0.05), 1))
PY
)"
echo "real pull: ${real} s, model: ${model} s"
python3 - "$real" "$model" <<'PY' || fail "the model is more than 3x off: change BANDWIDTH_MBPS, STREAM_MBPS and UNPACK_MBPS to match this machine"
import sys
real, model = float(sys.argv[1]), float(sys.argv[2])
ratio = max(real, model) / max(min(real, model), 0.1)
sys.exit(0 if ratio <= 3 else 1)
PY
echo "PASS: the model is within a factor of 3 of the real pull"
