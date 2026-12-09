#!/bin/bash
# Run the L4-P02 Sod case on 100, 200, 400, 800 cells, plus two variants: first order (upwind reconstruction) on 400 cells and maxCo 0.2 on 800 cells.
# Keeps the t = 0.2 line samples and logs in cases/L4-P02/runs/esi-v2412/<name>. Usage (repository root): bash tools/run_l4p02.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L4-P02/runs/esi-v2412; rm -rf "$OUT"; mkdir -p "$OUT"
run() {  # name nx firstorder
  w=$(mktemp -d); cp -r "$ROOT/cases/L4-P02/openfoam-esi/sod/." "$w"
  sed -i "s/(400 1 1)/($2 1 1)/" "$w/system/blockMeshDict"
  [ "$3" = co ] && sed -i 's/^maxCo .*/maxCo           0.2;/' "$w/system/controlDict"
  [ "$3" = 1 ] && sed -i 's/vanLeerV;/upwind phi;/; s/reconstruct(rho) vanLeer;/reconstruct(rho) upwind phi;/; s/reconstruct(T)   vanLeer;/reconstruct(T)   upwind phi;/' "$w/system/fvSchemes"
  (cd "$w" && ./Allrun > /dev/null)
  mkdir -p "$OUT/$1"; cp "$w/postProcessing/line/0.2/"*.xy "$OUT/$1/"; gzip -n -c "$w/log.solver" > "$OUT/$1/log.solver.gz"
  cp "$w/system/fvSchemes" "$w/system/controlDict" "$OUT/$1/"
  echo "$1: $(grep -c '^Time =' "$w/log.solver") time steps"; rm -rf "$w"
}
for n in 100 200 400 800; do run nx$n $n 0; done
run nx400_firstorder 400 1
run nx800_co0.2 800 co
