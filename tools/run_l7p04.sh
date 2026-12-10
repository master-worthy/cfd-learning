#!/bin/bash
# L7-P04: piston in a closed tube. Runs in ${RUNS:-runs}/L7-P04/<name>; histories, final x-profiles and logs to cases/L7-P04/runs/<esi-v2412|foundation-v13>/<name>.
#   slowN1, slowN2: slowPiston, 200 and 400 cells, dt 5e-6 / N
#   shockN1, shockN2, shockN4: shockPiston, 200, 400, 800 cells, dt 1e-6 / N
# Usage (repository root): [FLAV=foundation] [RUNS=/scratch] bash tools/run_l7p04.sh   (about 10 minutes on one core)
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
run() {   # name case N
  name=$1; c=$2; N=$3; d=${RUNS:-$ROOT/runs}/L7-P04/$FLAV-$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L7-P04/openfoam-$FLAV/$c" "$d"
  sed -i "s/^nx 200;/nx $((200*N));/" "$d/system/blockMeshDict"
  dt=$(grep -E "^deltaT" "$d/system/controlDict" | awk '{print $2}' | tr -d ';')
  sed -i "s/^deltaT .*/deltaT          $(python3 -c "print($dt/$N)");/" "$d/system/controlDict"
  (cd "$d" && sh ./Allrun > /dev/null)
  o=$ROOT/cases/L7-P04/runs/$OUTV/$name; rm -rf "$o"; mkdir -p "$o"
  for f in average mass pistonFace; do cp "$d"/postProcessing/$f/0/*.dat "$o/$f.dat"; done
  if [ "$FLAV" = foundation ]; then (cd "$d" && foamPostProcess -func writeCellCentres -latestTime > log.cc 2>&1); else (cd "$d" && postProcess -func writeCellCentres -latestTime > log.cc 2>&1); fi
  t=$(ls -d "$d"/[0-9]* | xargs -n1 basename | sort -g | tail -1)
  for f in p T U C; do [ -f "$d/$t/$f" ] && gzip -c "$d/$t/$f" > "$o/${f}_final.gz"; done
  [ -f "$d/$t/C" ] || gzip -c "$d/$t/Cx" > "$o/Cx_final.gz" 2>/dev/null || true
  cp "$d/log.checkMesh" "$o/"; tail -c 60000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  echo "$name done (t = $t)"
}
if [ $# -eq 3 ]; then run "$@"; exit 0; fi
run shockN1 shockPiston 1
run shockN2 shockPiston 2
run shockN4 shockPiston 4
run slowN1 slowPiston 1
run slowN2 slowPiston 2
