#!/bin/bash
# L9-P01: nozzle runs in runs/L9-P01/<case>_N<n>; centreline and summary to cases/L9-P01/runs/<version>/.
#   cases supersonicExit and shockInNozzle on meshes 100N x 10N, N = 1, 2, 4
# Usage (repository root): [FLAV=foundation] [RUNS=/scratch/dir] bash tools/run_l9p01.sh
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
O=$ROOT/cases/L9-P01/runs/$OUTV; mkdir -p "$O"; [ -f "$O/summary.csv" ] || echo "case,N,mdot_full,mdot_imbalance_pct,Me,pe,x_shock,t_end" > "$O/summary.csv"
for c in ${CASES:-supersonicExit shockInNozzle}; do for N in ${MESHES:-1 2 4}; do
  d=${RUNS:-$ROOT/runs}/L9-P01/${c}_N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L9-P01/openfoam-$FLAV/$c" "$d"
  sed -i "s/^nx 100;/nx $((100*N));/; s/^ny 10;/ny $((10*N));/" "$d/system/blockMeshDict"
  (cd "$d" && sh ./Allrun > /dev/null)
  mkdir -p "$O/${c}_N$N"; cp "$d/log.checkMesh" "$O/${c}_N$N/"; tail -c 20000 "$d/log.solver" | gzip > "$O/${c}_N$N/log.solver.gz"
  cp "$d"/postProcessing/outletFlow/*/surfaceFieldValue.dat "$O/${c}_N$N/outlet_mdot.dat"
  echo "$c,$N,$(python3 "$ROOT/tools/l9p01_read.py" "$d" "$O/${c}_N$N")" >> "$O/summary.csv"
  echo "$c N$N done"
done; done
