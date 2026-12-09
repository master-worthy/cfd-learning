#!/bin/bash
# Laptop WSL run (2026-12-09): ESI v2606 re-runs of the later problems with the repo run scripts, unchanged except
# the output tag esi-v2412 -> esi-v2606. Lowest CPU priority, one core. L3-P05 160x160 runs skipped (about 1 h each).
set -u
SRC="$1"; W="$HOME/cfdl-later-v2606"; rm -rf "$W"; mkdir -p "$W"; cp -r "$SRC/cases" "$SRC/tools" "$W/"
find "$W" -name Allrun -exec chmod +x {} +
sed -i 's/esi-v2412/esi-v2606/g' "$W"/tools/run_l*.sh
set +u; source /usr/lib/openfoam/openfoam2606/etc/bashrc; set -u
echo "ESI $WM_PROJECT_VERSION start $(date -Is)"; cd "$W"
back() { for d in cases/$1/runs/esi-v2606 runs/$1; do [ -d "$d" ] || continue; mkdir -p "$SRC/$d"; cp -r "$d"/. "$SRC/$d/"; done; }
step() { p=$1; shift; echo "== $p start $(date -Is)"; nice -n 19 "$@"; echo "== $p exit $? end $(date -Is)"; back $p; }
step L4-P04 bash tools/run_l4p04.sh
step L6-P01 bash tools/run_l6p01.sh
step L6-P02 bash tools/run_l6p02.sh
step L4-P02 bash tools/run_l4p02.sh
step L5-P03 bash tools/run_l5p03.sh
step L2-P02 bash tools/run_l2p02.sh esi-v2606
step L3-P01 bash tools/run_l3p01.sh
step L4-P03 bash tools/run_l4p03.sh
for a in "40 1" "40 2" "40 4" "40 8" "40 16" "40 32" "20 8" "80 8" "20 32" "80 32"; do step L3-P05 bash tools/run_l3p05.sh $a; done
step L3-P02 bash tools/run_l3p02.sh
# keep the repo light: drop full case folders under runs/, keep logs + last-time fields + postProcessing
echo "all done $(date -Is)"
