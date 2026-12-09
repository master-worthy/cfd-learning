#!/bin/bash
# Foundation (foamRun -solver functions, particles function object): Run the L5-P03 settling case with two particle integration schemes (analytical, Euler) and five time steps
# (1, 2, 5, 10, 20 us; tau = 13.9 us). Writes the particle velocity history to cases/L5-P03/runs/foundation-v$WM_PROJECT_VERSION/<scheme>_dt<us>.csv.
# Usage (repository root): bash tools/run_l5p03_foundation.sh
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L5-P03/runs/foundation-v$WM_PROJECT_VERSION; rm -rf "$OUT"; mkdir -p "$OUT"
for s in analytical Euler; do
  for us in 1 2 5 10 20; do
    w=$(mktemp -d); cp -r "$ROOT/cases/L5-P03/openfoam-foundation/settling/." "$w"
    sed -i "s/^deltaT .*/deltaT          ${us}e-6;/" "$w/system/controlDict"
    sed -i "s/U               analytical;/U               $s;/" "$w/constant/cloudProperties"
    (cd "$w" && ./Allrun > /dev/null)
    f=$OUT/${s}_dt${us}.csv; echo "t,v" > "$f"; echo "0,0" >> "$f"
    for d in $(cd "$w" && ls -d [0-9]* | sort -g); do
      [ -f "$w/$d/lagrangian/cloud/U" ] || continue
      v=$(grep -o '((.*))' "$w/$d/lagrangian/cloud/U" | tr -d '()' | awk '{printf "%.10e", -$2}')
      echo "$d,$v" >> "$f"
    done
    echo "$s dt=${us}us: $(tail -1 "$f")"; rm -rf "$w"
  done
done
