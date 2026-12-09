#!/bin/bash
# L3-P05, OpenFOAM Foundation: run the enclosure case for mesh n x n and nPhi rays per quadrant; stores qr and logs in
# cases/L3-P05/runs/foundation-v<version>/n<n>_phi<nPhi> (same layout as tools/run_l3p05.sh).
# Usage (repository root, Foundation sourced): bash tools/run_l3p05_foundation.sh            (the set below)
#                                              bash tools/run_l3p05_foundation.sh <n> <nPhi>  (one run)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
TAG=foundation-v$WM_PROJECT_VERSION
run() {
  n=$1; p=$2; d=$ROOT/runs/L3-P05-foundation/n${n}_phi${p}; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L3-P05/openfoam-foundation/enclosure" "$d"
  sed -i "s/(40 40 1)/($n $n 1)/" "$d/system/blockMeshDict"
  sed -i "s/^    nPhi        4;/    nPhi        $p;/" "$d/constant/radiationProperties"
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L3-P05/runs/$TAG/n${n}_phi${p}; mkdir -p "$o"
  gzip -n -c "$d/5/qr" > "$o/qr.gz"; cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip -n > "$o/log.solver.gz"
  echo "n=$n nPhi=$p done"
}
if [ $# -eq 2 ]; then run $1 $2; exit 0; fi
for p in 1 2 4 8 16 32; do run 40 $p; done
for n in 20 80; do run $n 8; done
for n in 20 80; do run $n 32; done      # 160 x 160 not run here (about an hour each in the ESI runs)
