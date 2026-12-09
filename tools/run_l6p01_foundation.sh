#!/bin/bash
# Foundation (foamRun -solver functions, scalarTransport function object): Run the L6-P01 mixing case on three meshes (500x20, 1000x40, 2000x80). Keeps the lower-wall sample, T, C and the log in
# cases/L6-P01/runs/foundation-v$WM_PROJECT_VERSION/ny<ny>. Usage (repository root): bash tools/run_l6p01_foundation.sh
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for m in "500 20" "1000 40" "2000 80"; do
  set -- $m; w=$(mktemp -d); cp -r "$ROOT/cases/L6-P01/openfoam-foundation/mixing/." "$w"
  sed -i "s/(1000 40 1)/($1 $2 1)/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  t=$(cd "$w" && ls -d [1-9]* | sort -n | tail -1); o=$ROOT/cases/L6-P01/runs/foundation-v$WM_PROJECT_VERSION/ny$2; rm -rf "$o"; mkdir -p "$o"
  cp "$w/postProcessing/wallLine/$t/lowerWall.xy" "$o/lowerWall_T.xy"; gzip -n -c "$w/$t/T" > "$o/T.gz"; gzip -n -c "$w/$t/C" > "$o/C.gz"; gzip -n -c "$w/log.solver" > "$o/log.solver.gz"
  echo "ny=$2: last T residual $(grep "Solving for T" "$w/log.solver" | tail -1 | grep -o "Initial residual = [0-9.e+-]*")"; rm -rf "$w"
done
