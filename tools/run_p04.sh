#!/bin/bash
# Run the L1-P04 ESI flat-plate case on three meshes (coarse, medium, fine = 1/2, 1, 2 x the downloaded mesh in each direction)
# and keep logs, profiles, wall shear and face centres in cases/L1-P04/runs/<tag>/.
# Usage: source <OpenFOAM ESI bashrc>; bash tools/run_p04.sh esi-v2412
set -e
TAG=${1:-esi-v2412}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/cases/L1-P04/runs/$TAG; mkdir -p "$OUT"
WORK=$(mktemp -d)
echo "mesh,nx_runin,nx_plate,ny,iterations" > "$OUT/runs.csv"
for m in "coarse 10 40 25" "medium 20 80 50" "fine 40 160 100"; do
  set -- $m; d=$WORK/$1; cp -r "$ROOT/cases/L1-P04/openfoam-esi/flatPlate" "$d"
  sed -i -E "s/\(20 50 1\) simpleGrading/($2 $4 1) simpleGrading/; s/\(80 50 1\) simpleGrading/($3 $4 1) simpleGrading/" "$d/system/blockMeshDict"
  (cd "$d" && ./Allrun >/dev/null)
  t=$(ls "$d/postProcessing/sampleLines"); o=$OUT/$1; mkdir -p "$o"
  cp "$d/postProcessing/sampleLines/$t/"*.xy "$d/log.checkMesh" "$o"/
  cp "$d/log.simpleFoam" "$o"/; gzip -f "$o/log.simpleFoam"
  python3 - "$d/$t" "$o/wall_shear.csv" <<'PY'
import re, sys, numpy as np
def patch_vec(path, patch):
    s = open(path).read(); j = s.index(patch, s.index('boundaryField')); seg = s[s.index('value', j):]
    body = seg[seg.index('(', seg.index('List<vector>')) + 1:]
    return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', body[:body.index('\n)')])])
t, out = sys.argv[1:]
tau, C = patch_vec(f'{t}/wallShearStress', 'plate'), patch_vec(f'{t}/C', 'plate')
with open(out, 'w') as fh:
    fh.write('# plate face centres x [m] and wall shear stress tau_w [Pa] (rho = 1), OpenFOAM wallShearStress\nx,tau_w\n')
    for x, tw in sorted(zip(C[:, 0], -tau[:, 0])): fh.write(f'{x:.6f},{tw:.8e}\n')
PY
  echo "$1,$2,$3,$4,$(grep -oE 'converged in [0-9]+' "$d/log.simpleFoam" | grep -oE '[0-9]+')" | tee -a "$OUT/runs.csv"
done
rm -rf "$WORK"
