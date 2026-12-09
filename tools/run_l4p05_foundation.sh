#!/bin/bash
# L4-P05, OpenFOAM Foundation (foamRun incompressibleFluid, non-conformal coupling): the same five runs as tools/run_l4p05.sh,
# stored in cases/L4-P05/runs/foundation-v<version>/<name>; torque rewritten to the ESI moment.dat layout.
# Usage (repository root): bash tools/run_l4p05_foundation.sh   or   bash tools/run_l4p05_foundation.sh <name> <N> <slide|static|conform>
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {   # name N mode
  name=$1; N=$2; mode=$3; d=$ROOT/runs/L4-P05-foundation/$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L4-P05/openfoam-foundation/slidingCouette" "$d"
  sed -i "s/^nr1 10;/nr1 $((10*N));/; s/^nr2 10;/nr2 $((10*N));/; s/^nt1 24;/nt1 $((24*N));/; s/^nt2 30;/nt2 $((30*N));/" "$d/system/blockMeshDict"
  sed -i "s/^deltaT .*/deltaT          $(python3 -c "print(0.01/$N)");/" "$d/system/controlDict"
  if [ "$mode" = static ]; then
    unlink "$d/constant/dynamicMeshDict"
    sed -i "s/type movingWallVelocity; value uniform (0 0 0);/type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); omega 1;/" "$d/0/U"
  fi
  if [ "$mode" = conform ]; then sed -i "s/^nt1 $((24*N));/nt1 $((30*N));/" "$d/system/blockMeshDict"; fi
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L4-P05/runs/foundation-v$WM_PROJECT_VERSION/$name; mkdir -p "$o"
  t=$(cd "$d" && ls -d [0-9]* | sort -g | tail -1)
  gzip -n -c "$d/$t/U" > "$o/U.gz"; gzip -n -c "$d/$t/C" > "$o/C.gz"; python3 "$ROOT/tools/foundation_moment.py" "$d/postProcessing/torque/0/forces.dat" "$o/moment.dat"
  cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip -n > "$o/log.solver.gz"
  echo "$name done: $(tail -1 "$o/moment.dat" | awk '{print $4}')"
}
if [ $# -eq 3 ]; then run "$@"; exit 0; fi
run slideN1 1 slide
run slideN2 2 slide
run staticN2 2 static
run conformN2 2 conform
run slideN4 4 slide
