#!/bin/bash
# Run the L1-P01 OpenFOAM ESI cases on 64², 128², 256² for Re = 100 and 1000, and keep compact results.
# Usage (OpenFOAM ESI environment sourced):  tools/run_p01.sh [work_dir]
# Output kept in the repo: cases/L1-P01/runs/esi-<version>/Re<Re>_N<N>/{log.*, U_cells.csv.gz, centreline_*.csv}
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${1:-/tmp/p01-runs}"
VER="$(foamVersion 2>/dev/null | sed 's/OpenFOAM-//' || echo unknown)"
[ -n "${WM_PROJECT_VERSION:-}" ] && VER="$WM_PROJECT_VERSION"
OUT="$ROOT/cases/L1-P01/runs/esi-$VER"
mkdir -p "$WORK" "$OUT"
for Re in 100 1000; do
  for N in 64 128 256; do
    c="$WORK/Re${Re}_N${N}"
    rm -rf "$c"; cp -r "$ROOT/cases/L1-P01/openfoam-esi/cavity_Re${Re}" "$c"
    sed -i "s/(128 128 1)/($N $N 1)/" "$c/system/blockMeshDict"
    ( cd "$c"
      blockMesh > log.blockMesh 2>&1
      checkMesh > log.checkMesh 2>&1
      simpleFoam > log.simpleFoam 2>&1
      postProcess -func sampleLines -latestTime > log.sample 2>&1 || echo "sampleLines failed (see log.sample)"
    )
    t="$(foamListTimes -case "$c" -latestTime 2>/dev/null | tail -1)"
    d="$OUT/Re${Re}_N${N}"; mkdir -p "$d"
    cp "$c"/log.blockMesh "$c"/log.checkMesh "$c"/log.simpleFoam "$c"/log.sample "$d"/
    python3 "$ROOT/tools/foam_extract.py" "$c/$t/U" "$N" "$d/U_cells.csv.gz"
    if [ -d "$c/postProcessing/sampleLines/$t" ]; then
      for f in "$c/postProcessing/sampleLines/$t"/*; do cp "$f" "$d/centreline_$(basename "$f")"; done
    fi
    echo "Re=$Re N=$N time=$t $(grep -m1 'converged in' "$c/log.simpleFoam" || echo 'NOT CONVERGED')"
  done
done
