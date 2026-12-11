#!/bin/bash
# L7-P12: eccentric journal bearing. Runs in ${RUNS:-runs}/L7-P12/<flav>-<name>; forces, checkMesh, log to cases/L7-P12/runs/<flavour>/<name>.
#   Usage: [FLAV=foundation] [RUNS=/scratch] bash tools/run_l7p12.sh <name> <variant: wall|mrf|sliding> <N> [dt]
#   Reference set: wall wall 1; mrf mrf 1; sliding sliding 1 0.002; wallN2 wall 2; slidingN2 sliding 2 0.001 (ESI)
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
name=$1; var=$2; N=$3; dt=${4:-0.002}
d=${RUNS:-$ROOT/runs}/L7-P12/$FLAV-$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
cp -r "$ROOT/cases/L7-P12/openfoam-$FLAV/bearing-$var" "$d"
sed -i "s/^nt  40;/nt  $((40*N));/; s/^nrr 8;/nrr $((8*N));/; s/^nrs 16;/nrs $((16*N));/" "$d/system/blockMeshDict"
[ "$var" = sliding ] && sed -i "s/^deltaT .*/deltaT          $dt;/" "$d/system/controlDict"
[ "$var" != sliding ] && sed -i "s/^endTime .*/endTime         $((2000*N));/" "$d/system/controlDict"
(cd "$d" && sh ./Allrun > /dev/null 2>&1) || true
o=$ROOT/cases/L7-P12/runs/$OUTV/$name; rm -rf "$o"; mkdir -p "$o"
if [ "$FLAV" = foundation ]; then cp "$d/postProcessing/forces/0/forces.dat" "$o/forces.dat"; else cp "$d/postProcessing/forces/0/moment.dat" "$o/forces.dat"; fi
cp "$d/log.checkMesh" "$o/"; tail -c 30000 "$d/log.solver" | gzip > "$o/log.solver.gz"
echo "$name done"
