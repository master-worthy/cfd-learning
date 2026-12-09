#!/bin/bash
# Run L2-P02: k-omega SST on ny = 40/80/160 (grading 60) and k-epsilon wall functions on ny = 3/6/12 (uniform).
# Keeps logs, cell-centre U/k/nut/C and wall shear in cases/L2-P02/runs/<tag>/<case>_ny<N>/.
# Usage: source <OpenFOAM ESI bashrc>; bash tools/run_l2p02.sh esi-v2412
set -e
TAG=${1:-esi-v2412}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L2-P02/runs/$TAG; mkdir -p "$OUT"
WORK=$(mktemp -d)
echo "case,ny,pressure_gradient_utau2,iterations" > "$OUT/runs.csv"
for m in "sst 40" "sst 80" "sst 160" "kepsWF 3" "kepsWF 6" "kepsWF 12"; do
  set -- $m; d=$WORK/$1_ny$2; cp -r "$ROOT/cases/L2-P02/openfoam-esi/$1" "$d"
  sed -i -E "s/\(1 [0-9]+ 1\) simpleGrading/(1 $2 1) simpleGrading/" "$d/system/blockMeshDict"
  (cd "$d" && ./Allrun >/dev/null)
  o=$OUT/$1_ny$2; mkdir -p "$o"; t=$(ls -d "$d"/[1-9]* | tail -1)
  for f in U k nut C; do cp "$t/$f" "$o/$f"; done
  cp "$d/postProcessing/wallShearStress/"*/wallShearStress.dat "$d/log.checkMesh" "$o"/
  cp "$d/log.simpleFoam" "$o"/; gzip -f "$o/log.simpleFoam"
  G=$(grep "pressure gradient =" "$d/log.simpleFoam" | tail -1 | sed 's/.*= //')
  echo "$1,$2,$G,$(grep -c '^Time = ' "$d/log.simpleFoam")" | tee -a "$OUT/runs.csv"
done
rm -rf "$WORK"
