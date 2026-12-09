#!/bin/bash
# Foundation (foamRun incompressibleFluid + scalarTransport): L6-P03: run the plane-jet case with 120 N x 40 N cells; stores U, s1, s2 and the cell centres in
# cases/L6-P03/runs/foundation-v$WM_PROJECT_VERSION/N<N>.
# Usage (repository root): bash tools/run_l6p03_foundation.sh        (N = 1 2 4)
#                          bash tools/run_l6p03_foundation.sh <N>    (one run)
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {
  N=$1; d=$ROOT/runs/L6-P03-foundation/N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L6-P03/openfoam-foundation/planeJet" "$d"
  sed -i "s/(120 40 1)/($((120*N)) $((40*N)) 1)/" "$d/system/blockMeshDict"
  (cd "$d" && ./Allrun > /dev/null)
  t=$(cd "$d" && ls -d [0-9]* | sort -n | tail -1)
  (cd "$d" && foamPostProcess -func writeCellCentres -time $t > /dev/null 2>&1)
  o=$ROOT/cases/L6-P03/runs/foundation-v$WM_PROJECT_VERSION/N$N; rm -rf "$o"; mkdir -p "$o"
  for f in U s1 s2 C; do gzip -n -c "$d/$t/$f" > "$o/$f.gz"; done
  echo "$t" > "$o/iterations.txt"
  cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip -n > "$o/log.solver.gz"
  echo "N=$N done ($t iterations)"
}
if [ $# -eq 1 ]; then run $1; exit 0; fi
for N in 1 2 4; do run $N; done
