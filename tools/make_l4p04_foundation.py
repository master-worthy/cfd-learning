#!/usr/bin/env python3
"""Write the L4-P04 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L4-P04/openfoam-foundation/couette.

ESI: simpleFoam. Foundation: foamRun -solver incompressibleFluid, steady (ddt steadyState, SIMPLE settings in the PIMPLE
dictionary). Same mesh, rotatingWallVelocity on the inner cylinder, tolerances, residualControl and torque function object.
Usage (repository root): python3 tools/make_l4p04_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L4-P04/openfoam-esi/couette')
D = os.path.join(ROOT, 'cases/L4-P04/openfoam-foundation/couette')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/U', '0/p', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
s = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', s.replace('transportModel  Newtonian;', 'viscosityModel  constant;'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     simpleFoam;', 'solver          incompressibleFluid;').replace('libs            (forces);', 'libs            ("libforces.so");')
w('system/controlDict', s)
w('system/fvSolution', fix(rd('system/fvSolution')).replace('SIMPLE\n{', 'PIMPLE      // steady: ddt steadyState, so these are SIMPLE iterations\n{'))
w('Allrun', fix(rd('Allrun')).replace('simpleFoam > log.solver', 'foamRun > log.solver').replace('postProcess -func', 'foamPostProcess -func').replace('simpleFoam', 'foamRun (incompressibleFluid, steady)'))
w('Allclean', fix(rd('Allclean')))
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
