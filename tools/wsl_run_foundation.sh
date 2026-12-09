#!/bin/bash
# Laptop WSL run (2026-12-09): Foundation OpenFOAM (openfoam.org v14) runs of the downloadable Foundation cases,
# on the same mesh series as the ESI run scripts. Lowest CPU priority, one core.
# Usage: wsl_run_foundation.sh "<Windows repo folder as /mnt/... path>"
set -u
SRC="$1"; W="$HOME/cfdl-foundation"; rm -rf "$W"; mkdir -p "$W"; cp -r "$SRC/cases" "$SRC/tools" "$W/"
find "$W" -name Allrun -exec chmod +x {} +
set +u; source /opt/openfoam14/etc/bashrc; set -u
TAG="foundation-v$WM_PROJECT_VERSION"; echo "$TAG start $(date -Is)"
run() {  # problem case label sed-expr
  p=$1; c=$2; lab=$3; ex=$4
  d="$W/work/$p/$lab"; rm -rf "$d"; mkdir -p "$(dirname "$d")"; cp -r "$W/cases/$p/openfoam-foundation/$c" "$d"
  [ -n "$ex" ] && sed -i -E "$ex" "$d/system/blockMeshDict"
  ( cd "$d" && nice -n 19 ./Allrun > log.Allrun 2>&1 )
  o="$SRC/cases/$p/runs/$TAG/$lab"; mkdir -p "$o"
  cp "$d"/log.* "$o"/; gzip -f "$o/log.foamRun"
  [ -d "$d/postProcessing" ] && cp -r "$d/postProcessing" "$o"/
  t=$(foamListTimes -case "$d" -latestTime 2>/dev/null | tail -1)
  it=$(grep -oE "converged in [0-9]+" "$d/log.foamRun" | grep -oE "[0-9]+" || echo "endTime($t)")
  echo "$p,$lab,$t,$it" | tee -a "$SRC/cases/runs_$TAG.csv"
  echo "$t" > "$o/latestTime"
  if [ "$p" = L1-P01 ]; then python3 "$W/tools/foam_extract.py" "$d/$t/U" "${lab##*_N}" "$o/U_cells.csv.gz"; fi
  for f in wallShearStress C Cx; do [ -f "$d/$t/$f" ] && cp "$d/$t/$f" "$o/${f}_latest"; done
}
echo "problem,run,latestTime,iterations" > "$SRC/cases/runs_$TAG.csv"
for Re in 100 1000; do for N in 64 128 256; do run L1-P01 cavity_Re$Re Re${Re}_N$N "s/\(128 128 1\)/($N $N 1)/"; done; done
for c in poiseuille couette developing; do for ny in 20 40 80; do
  nx=$([ $c = developing ] && echo $((ny*10)) || echo $((ny/5)))
  run L1-P02 $c ${c}_ny$ny "s/\(([0-9]+) ([0-9]+) 1\) simpleGrading/($nx $ny 1) simpleGrading/"; done; done
for ny in 10 20 40; do run L1-P03 developing developing_ny$ny "s/\(([0-9]+) ([0-9]+) 1\) simpleGrading/($((ny*15)) $ny 1) simpleGrading/"; done
for m in "coarse 10 40 25" "medium 20 80 50" "fine 40 160 100"; do set -- $m
  run L1-P04 flatPlate $1 "s/\(20 50 1\) simpleGrading/($2 $4 1) simpleGrading/; s/\(80 50 1\) simpleGrading/($3 $4 1) simpleGrading/"; done
run L2-P02 sst sst ""
run L2-P02 kepsWF kepsWF ""
rm -rf "$W/work"; echo "all done $(date -Is)"
