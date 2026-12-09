#!/bin/bash
# L3-P05: run the enclosure case for mesh n x n and nPhi rays per quadrant; stores qr and logs in cases/L3-P05/runs/esi-v2412/n<n>_phi<nPhi>.
# Usage (repository root): bash tools/run_l3p05.sh   (runs the set used on the site; the 160 x 160 runs take about an hour each)
#                          bash tools/run_l3p05.sh <n> <nPhi>   (one run)
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {
  n=$1; p=$2; d=$ROOT/runs/L3-P05/n${n}_phi${p}; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L3-P05/openfoam-esi/enclosure" "$d"
  sed -i "s/(40 40 1)/($n $n 1)/" "$d/system/blockMeshDict"
  sed -i "s/^    nPhi        4;/    nPhi        $p;/" "$d/constant/radiationProperties"
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L3-P05/runs/esi-v2412/n${n}_phi${p}; mkdir -p "$o"
  gzip -c "$d/5/qr" > "$o/qr.gz"; cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  echo "n=$n nPhi=$p done"
}
if [ $# -eq 2 ]; then run $1 $2; exit 0; fi       # one run: bash tools/run_l3p05.sh <n> <nPhi>
for p in 1 2 4 8 16 32; do run 40 $p; done
for n in 20 80 160; do run $n 8; done
for n in 20 80 160; do run $n 32; done
