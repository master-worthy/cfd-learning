#!/bin/bash
# L7-P10: overset cylinder runs in ${RUNS:-runs}/L7-P10/<name>; coefficients, probes, logs to cases/L7-P10/runs/esi-v2412/<name>.
#   Usage: [RUNS=/scratch] bash tools/run_l7p10.sh <name> <h> <endTime> [nt nr grading of the component]
#   Reference set: still 0 8 and move 0.1 8 (component 96 x 6 cells, about 12 min each on one core);
#   stillFine 0 8 48 12 2 and moveFine 0.1 8 48 12 2 (component 192 x 12, finer at the cylinder).
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
name=$1; h=$2; te=$3; nt=${4:-24}; nr=${5:-6}; gr=${6:-1}
d=${RUNS:-$ROOT/runs}/L7-P10/$name; rm -rf "$d"; mkdir -p "$d"
cp -r "$ROOT/cases/L7-P10/openfoam-esi/." "$d/"
python3 - "$d/oversetCylinder/0/pointDisplacement" "$h" <<'PY'
import sys, re
p, h = sys.argv[1], float(sys.argv[2]); s = open(p).read()
s = re.sub(r'\((\d\.\d{4}) \(0 ([0-9.e-]+) 0\)\)', lambda m: f'({m.group(1)} (0 {float(m.group(2)) * h / 0.1:.10f} 0))', s); open(p, 'w').write(s)
PY
sed -i "s/^endTime .*/endTime         $te;/" "$d/oversetCylinder/system/controlDict"
sed -i "s/^nt 24;/nt $nt;/; s/^nr 6;/nr $nr;/; s/^gr 1;/gr $gr;/" "$d/cylinderMesh/system/blockMeshDict"
(cd "$d/oversetCylinder" && sh ./Allrun > /dev/null 2>&1) || true
o=$ROOT/cases/L7-P10/runs/esi-v2412/$name; rm -rf "$o"; mkdir -p "$o"
c=$d/oversetCylinder
cp "$c"/postProcessing/coeffs/0/*.dat "$o/coeffs.dat"; cp "$c"/postProcessing/probes/0/p "$o/probes_p.dat"
cp "$c/log.checkMesh" "$o/"; tail -c 60000 "$c/log.solver" | gzip > "$o/log.solver.gz"
awk 'BEGIN{print "time,calculated,interpolated,hole"} /^Time = /{t=$3} /calculated   :/{c=$3} /interpolated :/{i=$3} /hole         :/{if(t!=lt){print t","c","i","$3; lt=t}}' "$c/log.solver" > "$o/overset_counts.csv"
(cd "$c" && postProcess -func writeCellCentres -time 1 > log.cc 2>&1 && python3 "$ROOT/tools/l7p10_celltypes.py" 1 > "$o/celltypes_t1.csv") || true
echo "last time: $(grep '^Time =' "$c/log.solver" | tail -1)" > "$o/last_time.txt"
echo "$name done"
