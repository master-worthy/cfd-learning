#!/bin/bash
# Fluent 2D meshes made from the OpenFOAM blockMesh meshes (multi-block cases), by tools/foam2d_to_fluent.py.
# L4-P01 cylinder: meshes N2 and N3; L6-P02 T-junction: cell sizes 0.05 and 0.025 m; L3-P03 exchanger: N1 and N2 (three cell zones); L4-P05 sliding Couette: N1 and N2 (zones rotor and stator, interface pair); L5-P04 column: 60 and 120 cells; L6-P03 plane jet: N1 and N2. Each is checked with fluentMeshToFoam + checkMesh.
# Work directory: /tmp/cfd_fluent_from_foam (created fresh). Usage (repository root): bash tools/make_fluent_from_foam.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
W=/tmp/cfd_fluent_from_foam
mkdir -p $W && find $W -mindepth 1 -delete
conv() {   # case_dir out.msh title bcs...
  python3 "$ROOT/tools/foam2d_to_fluent.py" "$@"
  mkdir -p $W/chk_$(basename "$1")/constant; cp -r "$1/system" $W/chk_$(basename "$1")/
  (cd $W/chk_$(basename "$1") && fluentMeshToFoam "$2" > /dev/null 2>&1 && checkMesh 2>&1 | grep -E "Mesh OK|cells:" | tr '\n' ' '; echo)
}
mkdir -p "$ROOT/cases/L4-P01/fluent-meshes" "$ROOT/cases/L6-P02/fluent-meshes"
for N in 2 3; do
  d=$W/cyl$N; cp -r "$ROOT/cases/L4-P01/openfoam-esi/cylinder" "$d"
  sed -i "s/^na 8;/na $((8*N));/; s/^nb 8;/nb $((8*N));/; s/^nc 9;/nc $((9*N));/; s/^nt 16;/nt $((16*N));/; s/^nr 16;/nr $((16*N));/; s/^nd 80;/nd $((80*N));/" "$d/system/blockMeshDict"
  sed -i "s/^writeFormat .*/writeFormat     ascii;/" "$d/system/controlDict"
  (cd "$d" && blockMesh > log.blockMesh 2>&1)
  c=$((4200*N*N))
  conv "$d" "$ROOT/cases/L4-P01/fluent-meshes/cylinder_N${N}_${c}cells.msh" "DFG cylinder channel, mesh N$N ($c cells), from the OpenFOAM blockMesh. CFD Learning L4-P01." \
       inlet=velocity-inlet outlet=pressure-outlet walls=wall cylinder=wall
done
for N in 2 4; do
  d=$W/tj$N; cp -r "$ROOT/cases/L6-P02/openfoam-esi/tjunction" "$d"
  sed -i "s/(30  10 1)/($((30*N)) $((10*N)) 1)/; s/(5 10 1)/($((5*N)) $((10*N)) 1)/; s/(55 10 1)/($((55*N)) $((10*N)) 1)/; s/(5 20 1)/($((5*N)) $((20*N)) 1)/" "$d/system/blockMeshDict"
  (cd "$d" && blockMesh > log.blockMesh 2>&1)
  h=$(python3 -c "print(0.1/$N)")
  conv "$d" "$ROOT/cases/L6-P02/fluent-meshes/tjunction_${h}m.msh" "T-junction, cell size $h m, from the OpenFOAM blockMesh. CFD Learning L6-P02." \
       inletMain=velocity-inlet inletBranch=velocity-inlet outlet=pressure-outlet walls=wall
done
mkdir -p "$ROOT/cases/L3-P03/fluent-meshes"
for N in 1 2; do
  d=$W/hx$N; cp -r "$ROOT/cases/L3-P03/openfoam-esi/counterflow" "$d"
  sed -i "s/fluidA (100 10 1)/fluidA ($((100*N)) $((10*N)) 1)/; s/solid  (100 4 1)/solid  ($((100*N)) $((4*N)) 1)/; s/fluidB (100 10 1)/fluidB ($((100*N)) $((10*N)) 1)/" "$d/system/blockMeshDict"
  (cd "$d" && blockMesh > log.blockMesh 2>&1)
  c=$((2400*N*N))
  conv "$d" "$ROOT/cases/L3-P03/fluent-meshes/counterflow_N${N}_${c}cells.msh" "Counterflow exchanger, mesh N$N ($c cells), from the OpenFOAM blockMesh. CFD Learning L3-P03." \
       inA=velocity-inlet outA=pressure-outlet inB=velocity-inlet outB=pressure-outlet wallA=wall wallB=wall solidEnds=wall zone:solid=solid
done
mkdir -p "$ROOT/cases/L4-P05/fluent-meshes"
for N in 1 2; do
  d=$W/sc$N; cp -r "$ROOT/cases/L4-P05/openfoam-esi/slidingCouette" "$d"
  sed -i "s/^nr1 10;/nr1 $((10*N));/; s/^nr2 10;/nr2 $((10*N));/; s/^nt1 24;/nt1 $((24*N));/; s/^nt2 30;/nt2 $((30*N));/" "$d/system/blockMeshDict"
  sed -i "s/^writeFormat .*/writeFormat     ascii;/" "$d/system/controlDict"
  (cd "$d" && blockMesh > log.blockMesh 2>&1)
  c=$((2160*N*N))
  conv "$d" "$ROOT/cases/L4-P05/fluent-meshes/sliding_couette_N${N}_${c}cells.msh" "Sliding-mesh Couette gap, mesh N$N ($c cells; cell zones rotor and stator, non-conformal interface), from the OpenFOAM blockMesh. CFD Learning L4-P05." \
       inner=wall outer=wall AMI1=interface AMI2=interface
done
mkdir -p "$ROOT/cases/L5-P04/fluent-meshes"
for N in 1 2; do
  d=$W/fb$N; cp -r "$ROOT/cases/L5-P04/openfoam-esi/fluidisedBed" "$d"
  sed -i "s/(1 60 1)/(1 $((60*N)) 1)/" "$d/system/blockMeshDict"
  (cd "$d" && blockMesh > log.blockMesh 2>&1)
  c=$((60*N))
  conv "$d" "$ROOT/cases/L5-P04/fluent-meshes/column_${c}cells.msh" "Fluidised-bed column 0.05 x 0.6 m, 1 x $c cells, from the OpenFOAM blockMesh. CFD Learning L5-P04." \
       inlet=velocity-inlet outlet=pressure-outlet walls=wall
done
mkdir -p "$ROOT/cases/L6-P03/fluent-meshes"
for N in 1 2; do
  d=$W/pj$N; cp -r "$ROOT/cases/L6-P03/openfoam-esi/planeJet" "$d"
  sed -i "s/(120 40 1)/($((120*N)) $((40*N)) 1)/" "$d/system/blockMeshDict"
  (cd "$d" && blockMesh > log.blockMesh 2>&1)
  c=$((4800*N*N))
  conv "$d" "$ROOT/cases/L6-P03/fluent-meshes/planejet_${c}cells.msh" "Half plane jet, x 10..70, y 0..20, $c cells, from the OpenFOAM blockMesh. CFD Learning L6-P03." \
       inlet=velocity-inlet outlet=pressure-outlet top=pressure-outlet axis=symmetry
done
