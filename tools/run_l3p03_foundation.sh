#!/bin/bash
# L3-P03, OpenFOAM Foundation: run the counterflow exchanger (foamMultiRun, energy only) for mesh factors N; stores the
# region T fields and logs in cases/L3-P03/runs/foundation-v<version>/N<N> in the same layout as tools/run_l3p03.sh.
# Usage (repository root, Foundation sourced): bash tools/run_l3p03_foundation.sh [N ...]    (default N = 1 2 4)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
TAG=foundation-v$WM_PROJECT_VERSION
for N in ${@:-1 2 4}; do
  it=$((1000 * N)); d=$ROOT/runs/L3-P03-foundation/N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L3-P03/openfoam-foundation/counterflow" "$d"
  sed -i "s/fluidA (100 10 1)/fluidA ($((100*N)) $((10*N)) 1)/; s/solid  (100 4 1)/solid  ($((100*N)) $((4*N)) 1)/; s/fluidB (100 10 1)/fluidB ($((100*N)) $((10*N)) 1)/" "$d/system/blockMeshDict"
  sed -i "s/^endTime         1000;/endTime         $it;/; s/^writeInterval   1000;/writeInterval   $((it/2));/" "$d/system/controlDict"
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L3-P03/runs/$TAG/N$N; mkdir -p "$o"
  for t in $((it/2)) $it; do for r in fluidA fluidB solid; do mkdir -p "$o/$t/$r"; gzip -n -c "$d/$t/$r/T" > "$o/$t/$r/T.gz"; done; done
  cp "$d/log.checkMesh" "$o/"; tail -c 100000 "$d/log.solver" | gzip -n > "$o/log.solver.gz"
  echo "N=$N done"
done
