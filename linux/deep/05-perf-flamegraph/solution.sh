#!/usr/bin/env bash
# Sample CPU stacks for 10 s inside the Colima VM and draw a flame graph. Status: not run.
# perf in the Colima VM and the FlameGraph scripts are installed by hand first (steps in README, not checked).
# shellcheck source-path=SCRIPTDIR
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DIR/work"

colima ssh -- sudo perf record -F 99 -a -g -o /tmp/perf.data -- sleep 10
colima ssh -- sudo perf report -i /tmp/perf.data --sort comm --stdio | head -20
colima ssh -- sudo perf script -i /tmp/perf.data > "$DIR/work/out.perf"
"${FLAMEGRAPH_DIR:?set FLAMEGRAPH_DIR to a FlameGraph checkout}/stackcollapse-perf.pl" "$DIR/work/out.perf" \
  | "$FLAMEGRAPH_DIR/flamegraph.pl" > "$DIR/work/flame.svg"
echo md5sum > "$DIR/answer.txt"
echo "open $DIR/work/flame.svg"
