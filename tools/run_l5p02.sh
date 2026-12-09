#!/bin/bash
# Run (or continue) the L5-P02 rising-bubble case with mesh factor N (40N x 80N cells) in runs/L5-P02/N<N>.
# Sets maxDeltaT = 0.002 / N (capillary limit). Usage (repository root): bash tools/run_l5p02.sh <N> [N ...]
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for N in "$@"; do
  d=$ROOT/runs/L5-P02/N$N
  if [ ! -d "$d" ]; then
    mkdir -p "$(dirname "$d")"; cp -r "$ROOT/cases/L5-P02/openfoam-esi/bubble" "$d"
    sed -i "s/(40 80 1)/($((40*N)) $((80*N)) 1)/" "$d/system/blockMeshDict"
    # capillary time-step limit (Brackbill et al.): dt < sqrt(rho_mean dx^3 / (2 pi sigma)) = 0.0075 / N^1.5; use 0.002 / N
    sed -i "s/^maxDeltaT .*/maxDeltaT       $(python3 -c "print(0.002/$N)");/" "$d/system/controlDict"
  fi
  (cd "$d" && ./Allrun > /dev/null)
  echo "N=$N: reached $(grep '^Time =' "$d/log.solver" | tail -1)"
done
