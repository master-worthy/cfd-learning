#!/bin/bash
# L7-P08: cylinder on a spring (six DOF). Runs in ${RUNS:-runs}/L7-P08/<flav>-<name>; centre-of-mass history and logs to
# cases/L7-P08/runs/<esi-v2412|foundation-v13>/<name>.
#   Usage: [FLAV=foundation] [RUNS=/scratch] bash tools/run_l7p08.sh <name> <N> <dt> <accelerationRelaxation> <nOuterCorrectors>
#   Reference set: base 1 0.005 0.4 10; N2 2 0.0025 0.4 10; relax1 1 0.005 1 10; weak 1 0.005 0.4 1
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
name=$1; N=$2; dt=$3; ar=$4; no=$5
d=${RUNS:-$ROOT/runs}/L7-P08/$FLAV-$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
cp -r "$ROOT/cases/L7-P08/openfoam-$FLAV/springCylinder" "$d"
sed -i "s/^nt 32;/nt $((32*N));/; s/^nr 30;/nr $((30*N));/" "$d/system/blockMeshDict"
sed -i "s/^deltaT .*/deltaT          $dt;/" "$d/system/controlDict"
sed -i -E "s/accelerationRelaxation [0-9.]+;/accelerationRelaxation $ar;/" "$d/constant/dynamicMeshDict"
sed -i -E "s/nOuterCorrectors +[0-9]+;/nOuterCorrectors    $no;/" "$d/system/fvSolution"
(cd "$d" && sh ./Allrun > /dev/null 2>&1) || true
o=$ROOT/cases/L7-P08/runs/$OUTV/$name; rm -rf "$o"; mkdir -p "$o"
awk '/^Time =/{t=$3} /Centre of mass/{c[t]=$0} END{for (k in c) print k, c[k]}' "$d/log.solver" | sed 's/s / /' | sort -g > "$o/centre_of_mass.dat"
cp "$d/log.checkMesh" "$o/"; tail -c 60000 "$d/log.solver" | gzip > "$o/log.solver.gz"
echo "last time: $(grep '^Time =' "$d/log.solver" | tail -1)" > "$o/last_time.txt"
echo "$name done"
