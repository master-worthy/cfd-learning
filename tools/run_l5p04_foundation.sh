#!/bin/bash
# Foundation (foamRun multiphaseEuler): L5-P04: run the fluidised-bed column with 60 N cells along the height; stores alpha.particles and U.water at every write (0.5 s) and
# the inlet/outlet pressure and solid-volume histories in cases/L5-P04/runs/foundation-v$WM_PROJECT_VERSION/N<N>.
# Usage (repository root): bash tools/run_l5p04_foundation.sh        (N = 1 2 4)
#                          bash tools/run_l5p04_foundation.sh <N>    (one run)
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {
  N=$1; d=$ROOT/runs/L5-P04-foundation/N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L5-P04/openfoam-foundation/fluidisedBed" "$d"
  sed -i "s/(1 60 1)/(1 $((60*N)) 1)/" "$d/system/blockMeshDict"
  [ -n "$END" ] && sed -i "s/^endTime .*/endTime         $END;/" "$d/system/controlDict"
  sed -i "s/^maxDeltaT       2e-3;/maxDeltaT       $(python3 -c "print(2e-3/$N)");/" "$d/system/controlDict"
  (cd "$d" && ./Allrun > /dev/null)
  o=$ROOT/cases/L5-P04/runs/foundation-v$WM_PROJECT_VERSION/N$N; rm -rf "$o"; mkdir -p "$o"
  for t in $(cd "$d" && ls -d [0-9]* | grep -v '^0$'); do
    mkdir -p "$o/$t"; for f in alpha.particles U.water; do gzip -n -c "$d/$t/$f" > "$o/$t/$f.gz"; done
  done
  cp "$d"/postProcessing/pIn/0/surfaceFieldValue.dat "$o/p_inlet.dat"; cp "$d"/postProcessing/pOut/0/surfaceFieldValue.dat "$o/p_outlet.dat"
  cp "$d"/postProcessing/solids/0/volFieldValue.dat "$o/solids.dat"
  tail -c 100000 "$d/log.solver" | gzip -n > "$o/log.solver.gz"
  echo "N=$N done"
}
if [ $# -eq 1 ]; then run $1; exit 0; fi
for N in 1 2; do run $N; done
END=15 run 4      # as the ESI N = 4 run: to 15 s (steady from about 5 s)
