#!/bin/bash
# Run the L6-P01 mixing case on three meshes (500x20, 1000x40, 2000x80). Keeps the lower-wall sample, T, C and the log in
# cases/L6-P01/runs/esi-v2412/ny<ny>. Usage (repository root): bash tools/run_l6p01.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for m in "500 20" "1000 40" "2000 80"; do
  set -- $m; w=$(mktemp -d); cp -r "$ROOT/cases/L6-P01/openfoam-esi/mixing/." "$w"
  sed -i "s/(1000 40 1)/($1 $2 1)/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  t=$(cd "$w" && ls -d [1-9]* | sort -n | tail -1); o=$ROOT/cases/L6-P01/runs/esi-v2412/ny$2; rm -rf "$o"; mkdir -p "$o"
  cp "$w"/postProcessing/wallLine/*/lowerWall_T.xy "$o/"; gzip -n -c "$w/$t/T" > "$o/T.gz"; gzip -n -c "$w/$t/C" > "$o/C.gz"; gzip -n -c "$w/log.solver" > "$o/log.solver.gz"
  echo "ny=$2: $(grep -o 'converged in [0-9]* iterations' "$w/log.solver")"; rm -rf "$w"
done
