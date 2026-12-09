#!/bin/bash
# Run the L3-P02 Foundation cavity cases. Results in cases/L3-P02/runs/foundation-v<version>/<Ra>_<n> (T, U, C at the
# converged iteration, the graphUniform lines and the solver log). Usage (repository root, Foundation sourced):
#   [MESHES="40 80 160"] bash tools/run_l3p02_foundation.sh [Ra-case ...]
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
TAG=foundation-v$WM_PROJECT_VERSION
for c in ${@:-Ra1e3 Ra1e4 Ra1e5 Ra1e6}; do
  for n in ${MESHES:-40 80 160}; do
    d=$ROOT/cases/L3-P02/runs/$TAG/${c}_$n
    rm -rf "$d"; mkdir -p "$(dirname "$d")"; cp -r "$ROOT/cases/L3-P02/openfoam-foundation/$c" "$d"
    sed -i "s/(80 80 1)/($n $n 1)/" "$d/system/blockMeshDict"
    (cd "$d" && ./Allrun > /dev/null)
    t=$(cd "$d" && ls -d [1-9]* | sort -n | tail -1)
    mkdir -p "$d/result"; cp "$d/$t/T" "$d/$t/U" "$d/$t/C" "$d/result/"; gzip -n -c "$d/log.solver" > "$d/result/log.solver.gz"; cp -r "$d/postProcessing" "$d/result/"
    (cd "$d" && rm -rf 0 constant system Allrun Allclean [1-9]* log.* case.foam postProcessing && mv result/* . && rmdir result && echo "$t" > latestTime)
    echo "$c n=$n: $(zcat "$d/log.solver.gz" | grep -o 'converged in [0-9]* iterations' || echo "endTime $t")"
  done
done
