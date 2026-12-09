#!/bin/bash
# Run the L6-P02 T-junction on three meshes (N = 1, 2, 4: cell size 0.1, 0.05, 0.025 m). Keeps the final U, phi, T, C and
# logs in cases/L6-P02/runs/esi-v2412/N<N>. Usage (repository root): bash tools/run_l6p02.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for N in 1 2 4; do
  w=$(mktemp -d); cp -r "$ROOT/cases/L6-P02/openfoam-esi/tjunction/." "$w"
  sed -i "s/(30  10 1)/($((30*N)) $((10*N)) 1)/; s/(5 10 1)/($((5*N)) $((10*N)) 1)/; s/(55 10 1)/($((55*N)) $((10*N)) 1)/; s/(5 20 1)/($((5*N)) $((20*N)) 1)/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  t=$(cd "$w" && ls -d [1-9]* | sort -n | tail -1); o=$ROOT/cases/L6-P02/runs/esi-v2412/N$N; rm -rf "$o"; mkdir -p "$o"
  for f in U phi T C; do gzip -n -c "$w/$t/$f" > "$o/$f.gz"; done
  for f in simpleFoam scalarTransportFoam; do gzip -n -c "$w/log.$f" > "$o/log.$f.gz"; done; cp "$w/log.checkMesh" "$o/"
  echo "N=$N: $(grep -h 'converged in' "$w/log.simpleFoam" "$w/log.scalarTransportFoam" | tr '\n' ' ')"; rm -rf "$w"
done
