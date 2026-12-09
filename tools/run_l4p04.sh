#!/bin/bash
# Run the L4-P04 Couette case on three meshes (nr x 4 nt = 10x48, 20x96, 40x192). Keeps U, p, C, torque and logs in
# cases/L4-P04/runs/esi-v2412/nr<nr>. Usage (repository root): bash tools/run_l4p04.sh
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for m in "10 12" "20 24" "40 48"; do
  set -- $m; w=$(mktemp -d); cp -r "$ROOT/cases/L4-P04/openfoam-esi/couette/." "$w"
  sed -i "s/^nr 20;/nr $1;/; s/^nt 24;/nt $2;/" "$w/system/blockMeshDict"
  (cd "$w" && ./Allrun > /dev/null)
  t=$(cd "$w" && ls -d [1-9]* | sort -n | tail -1); o=$ROOT/cases/L4-P04/runs/esi-v2412/nr$1; rm -rf "$o"; mkdir -p "$o"
  cp "$w/$t/U" "$w/$t/p" "$w/$t/C" "$w/postProcessing/torque/0/moment.dat" "$o/"; gzip -n -c "$w/log.solver" > "$o/log.solver.gz"
  echo "nr=$1: $(grep -o 'converged in [0-9]* iterations' "$w/log.solver"), torque $(tail -1 "$o/moment.dat" | awk '{print $4}')"; rm -rf "$w"
done
