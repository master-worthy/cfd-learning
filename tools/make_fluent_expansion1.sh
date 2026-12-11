#!/bin/bash
# Fluent 2D meshes for L9-P01 (nozzle), L12-P01 (porous plug) and L13-P01 (sloshing tank), converted from the OpenFOAM
# blockMesh meshes by tools/foam2d_to_fluent.py and checked with fluentMeshToFoam + checkMesh.
# Usage (repository root): bash tools/make_fluent_expansion1.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
W=/tmp/cfd_fluent_exp1; mkdir -p $W && find $W -mindepth 1 -delete
conv() {   # case_dir out.msh title bcs...
  python3 "$ROOT/tools/foam2d_to_fluent.py" "$@"
  mkdir -p $W/chk_$(basename "$1")/constant; cp -r "$1/system" $W/chk_$(basename "$1")/
  (cd $W/chk_$(basename "$1") && fluentMeshToFoam "$2" > /dev/null 2>&1 && checkMesh 2>&1 | grep -E "Mesh OK|cells:" | tr '\n' ' '; echo)
}
mesh() { (cd "$1" && sed -i "s/^writeFormat .*/writeFormat     ascii;/" system/controlDict && blockMesh > log.blockMesh 2>&1); }
mkdir -p "$ROOT"/cases/L9-P01/fluent-meshes "$ROOT"/cases/L12-P01/fluent-meshes "$ROOT"/cases/L13-P01/fluent-meshes
for N in 1 2; do
  d=$W/noz$N; cp -r "$ROOT/cases/L9-P01/openfoam-esi/supersonicExit" "$d"
  sed -i "s/^nx 100;/nx $((100*N));/; s/^ny 10;/ny $((10*N));/" "$d/system/blockMeshDict"; mesh "$d"
  conv "$d" "$ROOT/cases/L9-P01/fluent-meshes/nozzle_$((100*N))x$((10*N)).msh" "Half C-D nozzle $((100*N))x$((10*N)), from the OpenFOAM blockMesh. CFD Learning L9-P01." \
       inlet=pressure-inlet outlet=pressure-outlet wall=wall axis=symmetry
  d=$W/por$N; cp -r "$ROOT/cases/L12-P01/openfoam-esi/porousPlug" "$d"
  sed -i "s/^nx 10;/nx $((10*N));/; s/^nxx 20;/nxx $((20*N));/" "$d/system/blockMeshDict"; mesh "$d"
  conv "$d" "$ROOT/cases/L12-P01/fluent-meshes/porous_plug_$((50*N))x1.msh" "Porous plug channel $((50*N))x1, cell zones upstream/porous/downstream, from the OpenFOAM blockMesh. CFD Learning L12-P01." \
       inlet=velocity-inlet outlet=pressure-outlet walls=wall
  d=$W/tank$N; cp -r "$ROOT/cases/L13-P01/openfoam-esi/sloshingTank" "$d"
  sed -i "s/^nx 40;/nx $((40*N));/; s/^ny 32;/ny $((32*N));/" "$d/system/blockMeshDict"; mesh "$d"
  conv "$d" "$ROOT/cases/L13-P01/fluent-meshes/tank_$((40*N))x$((32*N)).msh" "Sloshing tank 1 x 0.8 m, $((40*N))x$((32*N)), from the OpenFOAM blockMesh. CFD Learning L13-P01." \
       floor=wall leftWall=wall rightWall=wall atmosphere=pressure-outlet
done
