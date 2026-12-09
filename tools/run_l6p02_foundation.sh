#!/bin/bash
# L6-P02, OpenFOAM Foundation (flow: foamRun incompressibleFluid; scalar: solver functions + scalarTransport): the same three
# meshes as tools/run_l6p02.sh, stored in cases/L6-P02/runs/foundation-v<version>/N<N> (U, phi from the converged flow; T, C
# from the scalar stage). Usage (repository root): bash tools/run_l6p02_foundation.sh
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for N in 1 2 4; do
  w=$(mktemp -d); cp -r "$ROOT/cases/L6-P02/openfoam-foundation/tjunction/." "$w"
  sed -i "s/(30  10 1)/($((30*N)) $((10*N)) 1)/; s/(5 10 1)/($((5*N)) $((10*N)) 1)/; s/(55 10 1)/($((55*N)) $((10*N)) 1)/; s/(5 20 1)/($((5*N)) $((20*N)) 1)/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  tf=$(cd "$w" && ls -d [1-9]* | sort -n | head -1); t=$(cd "$w" && ls -d [1-9]* | sort -n | tail -1)
  o=$ROOT/cases/L6-P02/runs/foundation-v$WM_PROJECT_VERSION/N$N; rm -rf "$o"; mkdir -p "$o"
  for f in U phi; do gzip -n -c "$w/$tf/$f" > "$o/$f.gz"; done; for f in T C; do gzip -n -c "$w/$t/$f" > "$o/$f.gz"; done
  for f in flow scalar; do gzip -n -c "$w/log.$f" > "$o/log.$f.gz"; done; cp "$w/log.checkMesh" "$o/"
  echo "N=$N: $(grep -h 'converged in' "$w/log.flow") ; last T residual $(grep 'Solving for T' "$w/log.scalar" | tail -1 | grep -o 'Initial residual = [0-9.e+-]*')"; rm -rf "$w"
done
