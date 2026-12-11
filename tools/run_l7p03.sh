#!/bin/bash
# L7-P03: cylinder oscillating in fluid at rest (Re = 100, KC = 5). Runs in ${RUNS:-runs}/L7-P03/<flav>-<name>;
# force history and logs to cases/L7-P03/runs/<esi-v2412|foundation-v13>/<name>.
#   Usage: [FLAV=foundation] [RUNS=/scratch] bash tools/run_l7p03.sh <name> <N> <dt> [diffusivity]
#   Reference set: base 1 0.0005; dt2 1 0.001 (ESI); optional: uniform 1 0.0005 uniform
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
name=$1; N=$2; dt=$3; diff=${4:-}
d=${RUNS:-$ROOT/runs}/L7-P03/$FLAV-$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
cp -r "$ROOT/cases/L7-P03/openfoam-$FLAV/oscillatingCylinder" "$d"
sed -i "s/^nt 64;/nt $((64*N));/; s/^nr 80;/nr $((80*N));/" "$d/system/blockMeshDict"
sed -i "s/^deltaT .*/deltaT          $dt;/" "$d/system/controlDict"
[ -n "$diff" ] && sed -i -E "s/diffusivity( +)quadratic inverseDistance \(cylinder\);/diffusivity\1$diff;/" "$d/constant/dynamicMeshDict"
(cd "$d" && sh ./Allrun > /dev/null 2>&1) || true
o=$ROOT/cases/L7-P03/runs/$OUTV/$name; rm -rf "$o"; mkdir -p "$o"
f=$(ls "$d"/postProcessing/forces/0/*.dat | grep -v moment | head -1); cp "$f" "$o/forces.dat"
cp "$d/log.checkMesh" "$o/"; tail -c 60000 "$d/log.solver" | gzip > "$o/log.solver.gz"
echo "last time: $(grep '^Time =' "$d/log.solver" | tail -1)" > "$o/last_time.txt"
echo "$name done"
