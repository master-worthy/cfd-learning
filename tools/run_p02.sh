#!/bin/bash
# Run the L1-P02 ESI cases on three meshes (ny = 20, 40, 80) and keep logs + sampled data.
# Usage: source <OpenFOAM ESI bashrc>; bash tools/run_p02.sh <tag, e.g. esi-v2412>
set -e
TAG=${1:-esi-v2412}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L1-P02/runs/$TAG
WORK=$(mktemp -d)
for c in poiseuille couette developing; do
  for ny in 20 40 80; do
    d=$WORK/${c}_ny$ny; cp -r "$ROOT/cases/L1-P02/openfoam-esi/$c" "$d"
    nx=$([ $c = developing ] && echo $((ny*10)) || echo $((ny/5)))
    sed -i -E "s/\(([0-9]+) ([0-9]+) 1\) simpleGrading/($nx $ny 1) simpleGrading/" "$d/system/blockMeshDict"
    (cd "$d" && ./Allrun >/dev/null)
    o=$OUT/${c}_ny$ny; mkdir -p "$o"
    cp "$d"/log.simpleFoam "$d"/log.checkMesh "$o"/
    gzip -f "$o"/log.simpleFoam
    t=$(ls "$d/postProcessing/sampleLines")
    cp "$d/postProcessing/sampleLines/$t/"*.xy "$o"/
    cp "$d/postProcessing/wallShearStress/0/wallShearStress.dat" "$o"/
    it=$(grep -oE "converged in [0-9]+" "$d/log.simpleFoam" | grep -oE "[0-9]+" || grep -c "^Time = " "$d/log.simpleFoam")
    rx=$(grep "Solving for Ux" "$d/log.simpleFoam" | tail -1 | sed -E "s/.*Initial residual = ([^,]+),.*/\1/")
    dp=$(grep "pressure gradient =" "$d/log.simpleFoam" | tail -1 | sed -E 's/.*= //' || true)
    echo "$c,$ny,$nx,$it,$rx,${dp:-}" | tee -a "$OUT/runs.csv"
  done
done
rm -rf "$WORK"
