#!/usr/bin/env python3
"""Write the L13-P01 OpenFOAM cases (ESI and Foundation): free linear sloshing in a 2D rectangular tank.
Tank 1 m wide, 0.8 m tall, open top; water depth h = 0.5 m; initial surface eta = a cos(pi x / L), a = 0.02 m, fluid at rest.
Built from the L5-P01 dam-break cases (same fluids, schemes and solver settings); only the mesh, the initial field,
the run length and the interface-height monitor change. Usage (repository root): python3 tools/make_l13p01_cases.py"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = '2D dam break, square column (Martin & Moyce 1952, n2 = 1) - CFD Learning (MWI), L5-P01'
NEW = 'Linear sloshing in a rectangular tank - CFD Learning (MWI), L13-P01'
BM = '''vertices ( (0 0 0) (1 0 0) (1 0.8 0) (0 0.8 0) (0 0 0.01) (1 0 0.01) (1 0.8 0.01) (0 0.8 0.01) );
nx 40;          // tools/run_l13p01.sh multiplies nx and ny by N
ny 32;
blocks ( hex (0 1 2 3 4 5 6 7) ($nx $ny 1) simpleGrading (1 1 1) );
boundary
(
    floor      { type wall; faces ( (0 1 5 4) ); }
    leftWall   { type wall; faces ( (0 4 7 3) ); }
    rightWall  { type wall; faces ( (1 2 6 5) ); }
    atmosphere { type patch; faces ( (3 7 6 2) ); }
);
defaultPatch { name frontAndBack; type empty; }
'''
INIT = '''#!/usr/bin/env python3
"""Write the initial water volume fraction 0/alpha.water for the surface eta(x) = h + a cos(pi x / L)
on the uniform nx x ny blockMesh of this tank (cells numbered x fastest). Each cell's fraction is the exact
area below the surface, from 50 sub-columns per cell. Usage: python3 init_alpha.py"""
import re, math
L, H, h, a = 1.0, 0.8, 0.5, 0.02
txt = open('system/blockMeshDict').read()
nx = int(re.search(r'^nx (\\d+);', txt, re.M).group(1)); ny = int(re.search(r'^ny (\\d+);', txt, re.M).group(1))
dx, dy = L / nx, H / ny
vals = []
for j in range(ny):
    y0 = j * dy
    for i in range(nx):
        s = 0.0
        for k in range(50):
            x = (i + (k + 0.5) / 50) * dx
            s += min(max((h + a * math.cos(math.pi * x / L) - y0) / dy, 0.0), 1.0)
        vals.append(s / 50)
s = open('0/alpha.water').read()
body = '\\n'.join(f'{v:.8g}' for v in vals)
s = re.sub(r'internalField\\s+uniform[^;]*;', f'internalField   nonuniform List<scalar>\\n{len(vals)}\\n(\\n{body}\\n);', s)
open('0/alpha.water', 'w').write(s)
'''
for fork in ('esi', 'foundation'):
    src = os.path.join(ROOT, f'cases/L5-P01/openfoam-{fork}/damBreak')
    d = os.path.join(ROOT, f'cases/L13-P01/openfoam-{fork}/sloshingTank')
    if os.path.isdir(d): shutil.rmtree(d)
    shutil.copytree(src, d, ignore=shutil.ignore_patterns('setFieldsDict', 'Allrun', 'Allclean'))
    for root, _, files in os.walk(d):
        for fn in files:
            p = os.path.join(root, fn); t = open(p).read().replace(OLD, NEW); open(p, 'w').write(t)
    bmp = f'{d}/system/blockMeshDict'; t = open(bmp).read()
    t = t[:t.index('scale')] + BM; open(bmp, 'w').write(t)
    cp = f'{d}/system/controlDict'; t = open(cp).read()
    t = re.sub(r'endTime\s+0.3;.*', 'endTime         6.0;            // about five sloshing periods', t)
    t = re.sub(r'writeInterval\s+0.002;.*', 'writeInterval   1;', t)
    t = re.sub(r'maxDeltaT\s+1e-3;', 'maxDeltaT       2e-3;           // about T/600', t)
    libs = '(fieldFunctionObjects)' if fork == 'esi' else '("libfieldFunctionObjects.so")'
    fo = f'''
functions
{{
    surfaceHeight      // interface height next to the left wall, and at mid-tank (a node of the first mode)
    {{
        type            interfaceHeight;
        libs            {libs};
        alpha           alpha.water;
        locations       ((0.005 0 0.005) (0.5 0 0.005));
        writeControl    timeStep;
        writeInterval   1;
    }}
}}
'''
    t = re.sub(r'\nfunctions\s*\{.*', '', t, flags=re.S).rstrip() + '\n' + fo
    open(cp, 'w').write(t)
    open(f'{d}/init_alpha.py', 'w').write(INIT)
    solver = 'interFoam' if fork == 'esi' else 'foamRun'
    open(f'{d}/Allrun', 'w').write(f'''#!/bin/sh
# L13-P01 sloshing tank, OpenFOAM {'ESI' if fork == 'esi' else 'Foundation (openfoam.org) v13'}: blockMesh, cosine surface (init_alpha.py), {solver} to t = 6 s.
cd "${{0%/*}}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
cp 0/alpha.water.orig 0/alpha.water
python3 init_alpha.py
{solver} > log.solver 2>&1
touch case.foam
echo "surface height history: postProcessing/surfaceHeight/0/height.dat (period: tools/l13p01_post.py)"
''')
    open(f'{d}/Allclean', 'w').write('#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* 0.[0-9]* 0/alpha.water log.* case.foam\n')
    os.chmod(f'{d}/Allrun', 0o755); os.chmod(f'{d}/Allclean', 0o755)
print('written')
