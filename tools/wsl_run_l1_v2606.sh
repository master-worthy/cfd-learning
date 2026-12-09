#!/bin/bash
# Laptop WSL run (2026-12-09): ESI v2606 re-runs of L1-P01..P04 at lowest CPU priority, one core.
# Copies the case files to the Linux filesystem, runs, and copies runs/esi-v2606 back to the Windows folder.
set -u
SRC="$1"                       # Windows repo folder, e.g. /mnt/e/Programming Projects/CFD Learning/cfd-learning
W="$HOME/cfdl-v2606"
rm -rf "$W"; mkdir -p "$W"; cp -r "$SRC/tools" "$SRC/cases" "$W/"
find "$W" -type f \( -name Allrun -o -name Allclean -o -name '*.sh' \) -exec chmod +x {} +
set +u; source /usr/lib/openfoam/openfoam2606/etc/bashrc; set -u
echo "OpenFOAM $WM_PROJECT_VERSION  start $(date -Is)"
cd "$W"
for p in 1 2 3 4; do
  echo "== P0$p start $(date -Is)"
  if [ $p = 1 ]; then nice -n 19 bash tools/run_p01.sh "$W/work-p01"; else nice -n 19 bash tools/run_p0$p.sh esi-v2606; fi
  echo "== P0$p exit $? end $(date -Is)"
  for d in cases/L1-P0$p/runs/*; do mkdir -p "$SRC/$d"; cp -r "$d"/. "$SRC/$d/"; done
done
rm -rf "$W/work-p01"
echo "all done $(date -Is)"
