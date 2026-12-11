#!/bin/bash
# L13-P01: sloshing runs in runs/L13-P01/N<n>; surface history and summary to cases/L13-P01/runs/<version>/.
#   meshes 40N x 32N, N = 1, 2, 4
# Usage (repository root): [FLAV=foundation] [RUNS=/scratch/dir] bash tools/run_l13p01.sh
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
O=$ROOT/cases/L13-P01/runs/$OUTV; mkdir -p "$O"; echo "N,cells,period_s,half_periods,first_crest_m,last_crest_m,log_decrement" > "$O/summary.csv"
for N in ${MESHES:-1 2 4}; do
  d=${RUNS:-$ROOT/runs}/L13-P01/N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L13-P01/openfoam-$FLAV/sloshingTank" "$d"
  sed -i "s/^nx 40;/nx $((40*N));/; s/^ny 32;/ny $((32*N));/" "$d/system/blockMeshDict"
  (cd "$d" && sh ./Allrun > /dev/null)
  o=$O/N$N; mkdir -p "$o"; cp "$d/log.checkMesh" "$o/"; tail -c 8000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  h=$(ls "$d"/postProcessing/surfaceHeight/0/height.dat); gzip -c "$h" > "$o/height.dat.gz"
  echo "$N,$((1280*N*N)),$(python3 "$ROOT/tools/l13p01_post.py" "$h" "$o/eta_wall.csv")" >> "$O/summary.csv"; echo "N$N done"
done
