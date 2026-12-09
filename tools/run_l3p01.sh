#!/bin/bash
# Run the L3-P01 laminar heated-pipe cases (cwt, chf) on three meshes: 400x10, 800x20, 1600x40 cells (axial x radial).
# Results land in cases/L3-P01/runs/esi-v2412/<case>_ny<ny>. Usage (repository root): bash tools/run_l3p01.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for c in cwt chf; do
  for m in "400 10" "800 20" "1600 40"; do
    set -- $m; d=$ROOT/cases/L3-P01/runs/esi-v2412/${c}_ny$2
    rm -rf "$d"; mkdir -p "$(dirname "$d")"; cp -r "$ROOT/cases/L3-P01/openfoam-esi/$c" "$d"
    sed -i "s/(800 20 1)/($1 $2 1)/" "$d/system/blockMeshDict"
    (cd "$d" && ./Allrun > /dev/null)
    t=$(cd "$d" && ls -d [1-9]* | sort -n | tail -1)
    mkdir -p "$d/result"; cp "$d/$t/T" "$d/$t/U" "$d/$t/C" "$d/result/"; gzip -n -c "$d/log.solver" > "$d/result/log.solver.gz"
    (cd "$d" && rm -rf constant/polyMesh [1-9]* log.* case.foam && mv result/* . && rmdir result)
    echo "$c ny=$2: $(zcat "$d/log.solver.gz" | grep -o 'converged in [0-9]* iterations')"
  done
done
