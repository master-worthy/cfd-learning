#!/bin/bash
# L12-P01: porous plug runs in runs/L12-P01/U<u>_N<n>; inlet pressure history and summary to cases/L12-P01/runs/<version>/.
#   inlet U = 0.5 and 2 m/s; porous block nx = 10N cells (50N cells in all), N = 1, 2, 4, 8
# Usage (repository root): [FLAV=foundation] [RUNS=/scratch/dir] bash tools/run_l12p01.sh
set -e
FLAV=${FLAV:-esi}
if [ "$FLAV" = foundation ]; then source /opt/openfoam13/etc/bashrc >/dev/null 2>&1 || true; OUTV=foundation-v13; else source /opt/mm/ofenv.sh >/dev/null 2>&1 || true; OUTV=esi-v2412; fi
ROOT=$(cd "$(dirname "$0")/.." && pwd)
O=$ROOT/cases/L12-P01/runs/$OUTV; mkdir -p "$O"; echo "U,N,cells_in_plug,iterations,dp_Pa" > "$O/summary.csv"
for u in 0.5 2; do for N in 1 2 4 8; do
  d=${RUNS:-$ROOT/runs}/L12-P01/U${u}_N$N; rm -rf "$d"; mkdir -p "$(dirname "$d")"
  cp -r "$ROOT/cases/L12-P01/openfoam-$FLAV/porousPlug" "$d"
  sed -i "s/^nx 10;/nx $((10*N));/; s/^nxx 20;/nxx $((20*N));/" "$d/system/blockMeshDict"
  sed -i "s/(0.5 0 0)/($u 0 0)/g" "$d/0/U"
  (cd "$d" && sh ./Allrun > /dev/null)
  o=$O/U${u}_N$N; mkdir -p "$o"; cp "$d/postProcessing/inletPressure/0/surfaceFieldValue.dat" "$o/inlet_p.dat"; cp "$d/log.checkMesh" "$o/"
  tail -c 8000 "$d/log.solver" | gzip > "$o/log.solver.gz"
  t=$(ls -d "$d"/[1-9]* | xargs -n1 basename | sort -n | tail -1)
  python3 - "$d/$t" "$o/cells.csv" <<'PY'
import re, sys
d, out = sys.argv[1:3]
def f(n, vec=False):
    s = open(f'{d}/{n}').read(); m = re.search(r'internalField\s+nonuniform\s+List<\w+>\s*\d+\s*\((.*?)\n\)\s*;', s, re.S)
    return [v.split()[0] for v in re.findall(r'\(([^()]+)\)', m.group(1))] if vec else m.group(1).split()
p, U, C = f('p'), f('U', True), f('C', True)
with open(out, 'w') as fh:
    fh.write('x,p_Pa,Ux\n')
    for c, pp, u in zip(C, p, U): fh.write(f'{float(c):.6f},{1.225*float(pp):.6f},{float(u):.9f}\n')
PY
  dp=$(tail -1 "$o/inlet_p.dat" | awk '{printf "%.6f", $2*1.225}')
  echo "$u,$N,$((10*N)),$t,$dp" >> "$O/summary.csv"; echo "U$u N$N done"
done; done
