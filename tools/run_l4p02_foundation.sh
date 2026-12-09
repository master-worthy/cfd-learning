#!/bin/bash
# L4-P02, OpenFOAM Foundation (foamRun -solver shockFluid): the same runs as tools/run_l4p02.sh, stored in
# cases/L4-P02/runs/foundation-v<version>/<name>. The t = 0.2 line sample is rewritten in the ESI column order
# (x, T, p, rho, Ux, Uy, Uz) so tools/plot_l4p02.py reads both. Usage (repository root): bash tools/run_l4p02_foundation.sh
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L4-P02/runs/foundation-v$WM_PROJECT_VERSION; mkdir -p "$OUT"
run() {  # name nx variant
  w=$(mktemp -d); cp -r "$ROOT/cases/L4-P02/openfoam-foundation/sod/." "$w"
  sed -i "s/(400 1 1)/($2 1 1)/" "$w/system/blockMeshDict"
  [ "$3" = co ] && sed -i 's/^maxCo .*/maxCo           0.2;/' "$w/system/controlDict"
  [ "$3" = 1 ] && sed -i 's/vanLeerV;/upwind phi;/; s/reconstruct(rho) vanLeer;/reconstruct(rho) upwind phi;/; s/reconstruct(T)   vanLeer;/reconstruct(T)   upwind phi;/' "$w/system/fvSchemes"
  (cd "$w" && ./Allrun > /dev/null)
  mkdir -p "$OUT/$1"
  awk '!/^#/ {print $1, $7, $6, $2, $3, $4, $5}' "$w/postProcessing/line/0.2/centreline.xy" > "$OUT/$1/centreline_T_p_rho_U.xy"
  gzip -n -c "$w/log.solver" > "$OUT/$1/log.solver.gz"; cp "$w/system/fvSchemes" "$w/system/controlDict" "$OUT/$1/"
  echo "$1: $(grep -c '^Time =' "$w/log.solver") time steps"; rm -rf "$w"
}
for n in 100 200 400 800; do run nx$n $n 0; done
run nx400_firstorder 400 1
run nx800_co0.2 800 co
