#!/bin/bash
# L4-P04, OpenFOAM Foundation (foamRun, incompressibleFluid, steady): the same three meshes as tools/run_l4p04.sh, stored in
# cases/L4-P04/runs/foundation-v<version>/nr<nr>. The torque is rewritten from forces.dat into the ESI moment.dat layout
# (time, total xyz, pressure xyz, viscous xyz) so tools/plot_l4p04.py reads both. Usage (repository root): bash tools/run_l4p04_foundation.sh
set -e
[ -n "$WM_PROJECT_DIR" ] || source /opt/openfoam13/etc/bashrc
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for m in "10 12" "20 24" "40 48"; do
  set -- $m; w=$(mktemp -d); cp -r "$ROOT/cases/L4-P04/openfoam-foundation/couette/." "$w"
  sed -i "s/^nr 20;/nr $1;/; s/^nt 24;/nt $2;/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  t=$(cd "$w" && ls -d [1-9]* | sort -n | tail -1); o=$ROOT/cases/L4-P04/runs/foundation-v$WM_PROJECT_VERSION/nr$1; rm -rf "$o"; mkdir -p "$o"
  cp "$w/$t/U" "$w/$t/p" "$w/$t/C" "$o/"; gzip -n -c "$w/log.solver" > "$o/log.solver.gz"
  python3 - "$w/postProcessing/torque/0/forces.dat" "$o/moment.dat" <<'PY'
import re, sys
out = open(sys.argv[2], 'w'); out.write('# Time total_x total_y total_z pressure_x pressure_y pressure_z viscous_x viscous_y viscous_z (from Foundation forces.dat)\n')
for l in open(sys.argv[1]):
    if l.startswith('#') or not l.strip(): continue
    v = [float(x) for x in re.findall(r'[-+0-9.eE]+', l.split(None, 1)[1])]
    pm, vm = v[6:9], v[9:12]
    out.write(l.split()[0] + ' ' + ' '.join(f'{x:.12e}' for x in [a + b for a, b in zip(pm, vm)] + pm + vm) + '\n')
PY
  echo "nr=$1: $(grep -o 'converged in [0-9]* iterations' "$w/log.solver"), torque $(tail -1 "$o/moment.dat" | awk '{print $4}')"; rm -rf "$w"
done
