#!/bin/bash
# Run the L3-P01 Foundation cases (cwt, chf) on the ESI mesh series 400x10, 800x20, 1600x40 (axial x radial).
# Results land in cases/L3-P01/runs/foundation-v<version>/<case>_ny<ny>, in the layout tools/plot_l3p01.py reads.
# Usage (repository root, Foundation environment sourced): bash tools/run_l3p01_foundation.sh
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
TAG=foundation-v$WM_PROJECT_VERSION
for c in cwt chf; do
  for m in "400 10" "800 20" "1600 40"; do
    set -- $m; d=$ROOT/cases/L3-P01/runs/$TAG/${c}_ny$2
    rm -rf "$d"; mkdir -p "$(dirname "$d")"; cp -r "$ROOT/cases/L3-P01/openfoam-foundation/$c" "$d"
    sed -i "s/(800 20 1)/($1 $2 1)/" "$d/system/blockMeshDict"
    (cd "$d" && ./Allrun > /dev/null)
    t=$(cd "$d" && ls -d [1-9]* | sort -n | tail -1)
    mkdir -p "$d/result"; cp "$d/$t/T" "$d/$t/U" "$d/$t/C" "$d/result/"; gzip -n -c "$d/log.solver" > "$d/result/log.solver.gz"
    (cd "$d" && rm -rf constant/polyMesh [1-9]* log.* case.foam postProcessing && mv result/* . && rmdir result)
    echo "$c ny=$2: $(zcat "$d/log.solver.gz" | grep -o 'converged in [0-9]* iterations')"
  done
done
