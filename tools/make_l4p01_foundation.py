#!/usr/bin/env python3
"""Write the L4-P01 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L4-P01/openfoam-foundation/cylinder.

ESI: pimpleFoam, parabolic inlet set by setExprBoundaryFields. Foundation: foamRun -solver incompressibleFluid; the inlet is
a fixedProfile polynomial in y, u = 4 Um y (H - y)/H^2 with Um = 1.5, H = 0.41 (no setExprBoundaryFields in Foundation).
forceCoeffs and probes as in the ESI case. Same mesh, schemes, tolerances, time step control and end time.
Usage (repository root): python3 tools/make_l4p01_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L4-P01/openfoam-esi/cylinder')
D = os.path.join(ROOT, 'cases/L4-P01/openfoam-foundation/cylinder')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

Um, H = 1.5, 0.41
c1, c2 = 4 * Um / H, -4 * Um / H ** 2
if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/p', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
w('0/U', fix(rd('0/U')).replace('inlet        { type fixedValue; value uniform (0 0 0); }',
  f'inlet\n    {{\n        type        fixedProfile;   // u = 4 Um y (H - y)/H^2, Um = {Um}, H = {H}: maximum 1.5, mean 1.0\n'
  f'        profile     polynomial ((0 0 0) ({c1:.12g} 0 0) ({c2:.12g} 0 0));\n        direction   (0 1 0);\n        origin      0;\n    }}'))
s = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', s.replace('transportModel  Newtonian;\n\n', 'viscosityModel  constant;\n\n'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     pimpleFoam;', 'solver          incompressibleFluid;')
s = s.replace('libs            (forces);', 'libs            ("libforces.so");').replace('libs            (sampling);', 'libs            ("libsampling.so");')
s = s.replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;')
w('system/controlDict', s)
s = fix(rd('system/fvSolution'))
w('system/fvSolution', s)
w('Allrun', '''#!/bin/sh
# L4-P01 cylinder in a channel, Re = 100 (DFG 2D-2), OpenFOAM Foundation: foamRun (incompressibleFluid) to t = 10 s.
cd "${0%/*}" || exit 1
if [ ! -d constant/polyMesh ]; then
    blockMesh > log.blockMesh 2>&1
    checkMesh > log.checkMesh 2>&1
fi
foamRun >> log.solver 2>&1
touch case.foam
echo "Cd, Cl history: postProcessing/coeffs/0/forceCoeffs.dat"
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* 0.[0-9]* log.* case.foam postProcessing\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
