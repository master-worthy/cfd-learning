#!/bin/bash
# Foundation (foamRun -solver shockFluid): run the L4-P03 ramp case on three meshes (factor 1, 2, 4: 80x60, 160x120, 320x240 cells). Keeps the final fields
# (p, T, U, C; Mach number = |U|/sqrt(1.4 T) in the plot script) and logs in cases/L4-P03/runs/foundation-v$WM_PROJECT_VERSION/n<factor>. Usage (repository root): bash tools/run_l4p03_foundation.sh [factors]
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for f in ${@:-1 2 4}; do
  w=$(mktemp -d); cp -r "$ROOT/cases/L4-P03/openfoam-foundation/wedge/." "$w"
  sed -i "s/^nRunIn  20;/nRunIn  $((20*f));/; s/^nRamp   60;/nRamp   $((60*f));/; s/^nHeight 60;/nHeight $((60*f));/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  t=$(cd "$w" && ls -d [0-9]* | sort -g | tail -1)
  o=$ROOT/cases/L4-P03/runs/foundation-v$WM_PROJECT_VERSION/n$f; rm -rf "$o"; mkdir -p "$o"
  cp "$w/$t/p" "$w/$t/T" "$w/$t/U" "$w/$t/C" "$o/"; cp "$w/postProcessing/rampPressure/0/surfaceFieldValue.dat" "$o/rampPressure.dat"
  gzip -n -c "$w/log.solver" > "$o/log.solver.gz"; gzip -n -f "$o/p" "$o/T" "$o/U" "$o/C"
  echo "n$f: t = $t, $(grep -c '^Time =' "$w/log.solver") steps, ramp p $(tail -1 "$o/rampPressure.dat" | awk '{print $2}')"; rm -rf "$w"
done
