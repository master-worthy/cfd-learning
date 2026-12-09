#!/bin/bash
# L4-P05: sliding-mesh Couette runs in runs/L4-P05/<name>; stores U, C, torque history and logs in cases/L4-P05/runs/esi-v2412/<name>.
#   slideN1, slideN2, slideN4: rotating inner ring (slideN4 was run to t = 6 s on the site: endTime changed during the run), non-conformal AMI (24/30 cells per quarter x N), dt = 0.01/N
#   staticN2: same mesh, no mesh motion (inner wall rotatingWallVelocity): AMI interpolation error alone
#   conformN2: rotating inner ring with 30 cells per quarter on both sides (interface matches only at some instants)
# Usage (repository root): bash tools/run_l4p05.sh   (all five; slideN4 takes about 40 minutes on one core)
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {   # name N mode
  name=$1; N=$2; mode=$3; d=$ROOT/runs/L4-P05/$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L4-P05/openfoam-esi/slidingCouette" "$d"
  sed -i "s/^nr1 10;/nr1 $((10*N));/; s/^nr2 10;/nr2 $((10*N));/; s/^nt1 24;/nt1 $((24*N));/; s/^nt2 30;/nt2 $((30*N));/" "$d/system/blockMeshDict"
  sed -i "s/^deltaT .*/deltaT          $(python3 -c "print(0.01/$N)");/" "$d/system/controlDict"
  if [ "$mode" = static ]; then
    sed -i "s/^dynamicFvMesh .*/dynamicFvMesh   staticFvMesh;/" "$d/constant/dynamicMeshDict"
    sed -i "s/type movingWallVelocity; value uniform (0 0 0);/type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); omega 1;/" "$d/0/U"
  fi
  if [ "$mode" = conform ]; then sed -i "s/^nt1 $((24*N));/nt1 $((30*N));/" "$d/system/blockMeshDict"; fi
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L4-P05/runs/esi-v2412/$name; mkdir -p "$o"
  t=$(cd "$d" && foamListTimes -latestTime 2>/dev/null | tail -1)
  gzip -c "$d/$t/U" > "$o/U.gz"; gzip -c "$d/$t/C" > "$o/C.gz"; cp "$d/postProcessing/torque/0/moment.dat" "$o/"
  cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  echo "$name done: $(tail -1 "$d/postProcessing/torque/0/moment.dat" | awk '{print $4}')"
}
if [ $# -eq 3 ]; then run "$@"; exit 0; fi     # one run: bash tools/run_l4p05.sh <name> <N> <slide|static|conform>
run slideN1 1 slide
run slideN2 2 slide
run staticN2 2 static
run conformN2 2 conform
run slideN4 4 slide
