#!/bin/bash
# Foundation (foamRun incompressibleVoF): run the L5-P01 dam-break case with mesh factor N (20N cells per column width a) in runs/L5-P01/N<N>.
# Usage (repository root): bash tools/run_l5p01_foundation.sh <N> [N ...]
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for N in "$@"; do
  d=$ROOT/runs/L5-P01-foundation/N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L5-P01/openfoam-foundation/damBreak" "$d"
  sed -i "s/(120 40 1)/($((120*N)) $((40*N)) 1)/" "$d/system/blockMeshDict"
  (cd "$d" && ./Allrun > /dev/null)
  echo "N=$N: $(grep '^Time =' "$d/log.solver" | tail -1)"
done
