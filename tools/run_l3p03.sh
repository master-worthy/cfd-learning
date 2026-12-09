#!/bin/bash
# L3-P03: run the counterflow exchanger for mesh factors N (cells 100N x 24N); stores the region T fields and logs in
# cases/L3-P03/runs/esi-v2412/N<N>. Writes at half and full iteration count so convergence can be checked.
# Usage (repository root): bash tools/run_l3p03.sh        (N = 1 2 4)
#                          bash tools/run_l3p03.sh <N>    (one run)
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {
  N=$1; it=$((1000 * N)); d=$ROOT/runs/L3-P03/N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L3-P03/openfoam-esi/counterflow" "$d"
  sed -i "s/fluidA (100 10 1)/fluidA ($((100*N)) $((10*N)) 1)/; s/solid  (100 4 1)/solid  ($((100*N)) $((4*N)) 1)/; s/fluidB (100 10 1)/fluidB ($((100*N)) $((10*N)) 1)/" "$d/system/blockMeshDict"
  sed -i "s/^endTime         1000;/endTime         $it;/; s/^writeInterval   1000;/writeInterval   $((it/2));/" "$d/system/controlDict"
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L3-P03/runs/esi-v2412/N$N; mkdir -p "$o"
  for t in $((it/2)) $it; do for r in fluidA fluidB solid; do mkdir -p "$o/$t/$r"; gzip -c "$d/$t/$r/T" > "$o/$t/$r/T.gz"; done; done
  cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  echo "N=$N done"
}
if [ $# -eq 1 ]; then run $1; exit 0; fi
for N in 1 2 4; do run $N; done      # N = 8 (153 600 cells) needs about 1.4 s per iteration here: not run
