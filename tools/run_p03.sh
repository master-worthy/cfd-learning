#!/bin/bash
# Run the L1-P03 ESI cases: icoFoam on ny = 10, 20, 40 (nx = 15 ny, time step scaled with the cell size),
# and the simpleFoam variant on ny = 20. Keeps logs and sampled data in cases/L1-P03/runs/<tag>/.
# Usage: source <OpenFOAM ESI bashrc>; bash tools/run_p03.sh esi-v2412 [simple]   (simple = only the simpleFoam variant)
set -e
TAG=${1:-esi-v2412}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L1-P03/runs/$TAG; mkdir -p "$OUT"
WORK=$(mktemp -d)
run() {  # case ny
  c=$1; ny=$2; nx=$((ny*15)); d=$WORK/${c}_ny$ny
  cp -r "$ROOT/cases/L1-P03/openfoam-esi/$c" "$d"
  sed -i -E "s/\(([0-9]+) ([0-9]+) 1\) simpleGrading/($nx $ny 1) simpleGrading/" "$d/system/blockMeshDict"
  if [ "$c" = developing ]; then   # icoFoam: keep the Courant number at about 0.5
    dt=$(python3 -c "print(0.25*15/$nx)")
    sed -i -E "s/^deltaT .*/deltaT          $dt;/" "$d/system/controlDict"
  fi
  (cd "$d" && ./Allrun >/dev/null)
  o=$OUT/${c}_ny$ny; mkdir -p "$o"
  log=$(ls "$d"/log.icoFoam "$d"/log.simpleFoam 2>/dev/null | head -1)
  cp "$log" "$d/log.checkMesh" "$o"/; gzip -f "$o/$(basename "$log")"
  t=$(ls "$d/postProcessing/sampleLines")
  cp "$d/postProcessing/sampleLines/$t/"*.xy "$o"/
  cp "$d/postProcessing/wallShearStress/"*/wallShearStress.dat "$o"/
  echo "$c,$ny,$nx,$(grep -c '^Time = ' "$log")" | tee -a "$OUT/runs.csv"
}
if [ "${2:-all}" = all ]; then
  echo "case,ny,nx,steps" > "$OUT/runs.csv"
  for ny in 10 20 40; do run developing $ny; done
fi
run developing-simpleFoam 20
rm -rf "$WORK"
