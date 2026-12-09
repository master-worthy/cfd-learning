#!/bin/bash
# Run the L3-P02 cavity cases on three meshes (40, 80, 160 cells per side). Results land in runs/L3-P02/<Ra>_<n>.
# Usage (repository root): [MESHES="40 80 160"] bash tools/run_l3p02.sh [Ra-case ...]   (cases run one after another; start several copies with different cases to use more cores)
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
CASES=${@:-Ra1e3 Ra1e4 Ra1e5 Ra1e6}
for c in $CASES; do
  for n in ${MESHES:-40 80 160}; do
    d=$ROOT/runs/L3-P02/${c}_$n
    rm -rf "$d"; mkdir -p "$(dirname "$d")"; cp -r "$ROOT/cases/L3-P02/openfoam-esi/$c" "$d"
    sed -i "s/(80 80 1)/($n $n 1)/" "$d/system/blockMeshDict"
    sed -i "s/^endTime .*/endTime         60000;/; s/^writeInterval .*/writeInterval   60000;/" "$d/system/controlDict"
    (cd "$d" && ./Allrun && postProcess -func writeCellCentres -latestTime > log.cc 2>&1) | tail -1
    echo "$c n=$n done"
  done
done
