#!/bin/bash
# L7-P02: cylinder moved up and back by mesh smoothing in the DFG 2D-1 channel. Runs in ${RUNS:-runs}/L7-P02/<flav>-<name>;
# force coefficients, probes, checkMesh at t = 0, 1 (highest position) and 20, and logs to cases/L7-P02/runs/<esi-v2412|foundation-v13>/<name>.
#   static   : no mesh motion (reference on the same mesh)
#   uniform, invDist, quadInvDist : displacementLaplacian with diffusivity uniform / inverseDistance (cylinder) / quadratic inverseDistance (cylinder)
#   sbr      : displacementSBRStress (solid-body-rotation stress, an elastic-type smoother), diffusivity uniform (ESI)
#   <name>H2 : the same with a move of 0.1 m (two radii) instead of 0.05 m
#   <name>N2 : mesh factor 2 (16 800 cells)
# Usage (repository root): [FLAV=foundation] [RUNS=/scratch] bash tools/run_l7p02.sh <name> <variant> <N> <h> [endTime]
#   (the reference uniformN2 run was stopped at t = 10 s; the 16 800-cell runs are compared at t = 10 s)
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; CM=checkMesh; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; CM=checkMesh; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
name=$1; v=$2; N=$3; h=$4; d=${RUNS:-$ROOT/runs}/L7-P02/$FLAV-$name; rm -rf "$d"; mkdir -p "$(dirname "$d")"
cp -r "$ROOT/cases/L7-P02/openfoam-$FLAV/movingCylinder" "$d"
B=$d/system/blockMeshDict
[ -n "$5" ] && sed -i "s/^endTime .*/endTime         $5;/" "$d/system/controlDict"
sed -i "s/^na 8;/na $((8*N));/; s/^nb 8;/nb $((8*N));/; s/^nc 9;/nc $((9*N));/; s/^nt 16;/nt $((16*N));/; s/^nr 16;/nr $((16*N));/; s/^nd 80;/nd $((80*N));/" "$B"
python3 - "$d/0/pointDisplacement" "$h" <<'PY'
import sys, re
p, h = sys.argv[1], float(sys.argv[2]); s = open(p).read()
s = re.sub(r'\((\d\.\d{4}) \(0 ([0-9.e-]+) 0\)\)', lambda m: f'({m.group(1)} (0 {float(m.group(2)) * h / 0.05:.10f} 0))', s); open(p, 'w').write(s)
PY
DM=$d/constant/dynamicMeshDict
case $v in
  static) if [ "$FLAV" = foundation ]; then sed -i '/^mover/,$d' "$DM"; else sed -i 's/^dynamicFvMesh .*/dynamicFvMesh   staticFvMesh;/' "$DM"; fi ;;
  uniform) ;;
  invDist) sed -i -E 's/diffusivity( +)uniform;/diffusivity\1inverseDistance (cylinder);/' "$DM" ;;
  quadInvDist) sed -i -E 's/diffusivity( +)uniform;/diffusivity\1quadratic inverseDistance (cylinder);/' "$DM" ;;
  sbr) sed -i 's/^motionSolver    displacementLaplacian;/motionSolver    displacementSBRStress;/; s/^displacementLaplacianCoeffs/displacementSBRStressCoeffs/' "$DM" ;;
esac
(cd "$d" && sh ./Allrun > /dev/null 2>&1)
o=$ROOT/cases/L7-P02/runs/$OUTV/$name; rm -rf "$o"; mkdir -p "$o"
cp "$d"/postProcessing/coeffs/0/*.dat "$o/coeffs.dat"; cp "$d"/postProcessing/probes/0/p "$o/probes_p.dat"
for t in 0 1 20 $(cd "$d" && ls -d [0-9]* | sort -g | tail -1); do (cd "$d" && $CM -time $t > "$o/checkMesh_t$t.log" 2>&1 || true); done
echo "last time: $(grep '^Time =' "$d/log.solver" | tail -1)" > "$o/last_time.txt"; tail -c 60000 "$d/log.solver" | gzip > "$o/log.solver.gz"
echo "$name done"
