#!/bin/bash
# L7-P01: piston channel runs in runs/L7-P01/<name>; probe, piston pressure, U min/max and logs to cases/L7-P01/runs/esi-v2412/<name>.
#   uniN1, uniN2, uniN4: diffusivity uniform, mesh 40N x 10N, dt = 0.01/N
#   invN2: diffusivity inverseDistance (piston), N = 2
#   eulerN2: uniform, N = 2, Euler time scheme instead of backward
# Usage (repository root): [RUNS=/scratch/dir] bash tools/run_l7p01.sh   (all five, about a minute on one core)
set -e
FLAV=${FLAV:-esi}   # FLAV=foundation runs the openfoam.org case on v13 (output to foundation-v13)
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {   # name N variant
  name=$1; N=$2; v=$3; d=${RUNS:-$ROOT/runs}/L7-P01/$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L7-P01/openfoam-$FLAV/pistonChannel" "$d"
  sed -i "s/^nx 40;/nx $((40*N));/; s/^ny 10;/ny $((10*N));/" "$d/system/blockMeshDict"
  sed -i "s/^deltaT .*/deltaT          $(python3 -c "print(0.01/$N)");/" "$d/system/controlDict"
  [ "$v" = inv ] && sed -i -E 's/diffusivity( +)uniform;/diffusivity\1inverseDistance (piston);/' "$d/constant/dynamicMeshDict"
  [ "$v" = euler ] && sed -i 's/default backward;/default Euler;/' "$d/system/fvSchemes"
  (cd "$d" && sh ./Allrun > /dev/null)
  o=$ROOT/cases/L7-P01/runs/$OUTV/$name; rm -rf "$o"; mkdir -p "$o"
  cp "$d/postProcessing/probes/0/U" "$o/probe_U.dat"; cp "$d/postProcessing/probes/0/p" "$o/probe_p.dat"
  cp "$d/postProcessing/pistonPressure/0/surfaceFieldValue.dat" "$o/piston_p.dat"
  if [ "$FLAV" = foundation ]; then cp "$d/postProcessing/Umax/0/volFieldValue.dat" "$o/U_max.dat"; cp "$d/postProcessing/Umin/0/volFieldValue.dat" "$o/U_min.dat"
  else cp "$d/postProcessing/velocityRange/0/fieldMinMax.dat" "$o/U_minmax.dat"; fi
  cp "$d/log.checkMesh" "$o/"; tail -c 60000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  echo "$name done"
}
if [ $# -eq 3 ]; then run "$@"; exit 0; fi
run uniN1 1 uni
run uniN2 2 uni
run uniN4 4 uni
run invN2 2 inv
run eulerN2 2 euler
