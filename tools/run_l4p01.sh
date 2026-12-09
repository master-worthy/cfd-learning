#!/bin/bash
# Run (or continue) the L4-P01 cylinder case with mesh factor N (1, 2, 3) in runs/L4-P01/N<N> to endTime (default 10 s; the shedding is periodic from about t = 6 s).
# pimpleFoam restarts from the latest written time, so an interrupted run can simply be started again.
# Usage (repository root): bash tools/run_l4p01.sh <N> [endTime]
set -e
source /opt/mm/ofenv.sh >/dev/null 2>&1 || true
ROOT=$(cd "$(dirname "$0")/.." && pwd)
N=$1; END=${2:-10}
d=$ROOT/runs/L4-P01/N$N
if [ ! -d "$d" ]; then
  mkdir -p "$(dirname "$d")"; cp -r "$ROOT/cases/L4-P01/openfoam-esi/cylinder" "$d"
  sed -i "s/^na 8;/na $((8*N));/; s/^nb 8;/nb $((8*N));/; s/^nc 9;/nc $((9*N));/; s/^nt 16;/nt $((16*N));/; s/^nr 16;/nr $((16*N));/; s/^nd 80;/nd $((80*N));/" "$d/system/blockMeshDict"
fi
sed -i "s/^endTime .*/endTime         $END;/" "$d/system/controlDict"
(cd "$d" && ./Allrun > /dev/null)
echo "N=$N: reached $(grep '^Time =' "$d/log.solver" | tail -1)"
