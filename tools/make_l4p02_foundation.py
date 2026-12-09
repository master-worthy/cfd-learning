#!/usr/bin/env python3
"""Write the L4-P02 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L4-P02/openfoam-foundation/sod.

ESI: rhoCentralFoam. Foundation: foamRun -solver shockFluid, the same Kurganov central scheme with vanLeer reconstruction,
one PIMPLE outer pass (as rhoCentralFoam). Same mesh, initial states, gas (R = 1, gamma = 1.4, inviscid), maxCo and line sample.
Usage (repository root): python3 tools/make_l4p02_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L4-P02/openfoam-esi/sod')
D = os.path.join(ROOT, 'cases/L4-P02/openfoam-foundation/sod')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', 'system/setFieldsDict', '0.orig/T', '0.orig/U', '0.orig/p', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
w('constant/physicalProperties', fix(rd('constant/thermophysicalProperties')).replace('object      thermophysicalProperties;', 'object      physicalProperties;').replace('Hf 0;', 'hf 0;'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     rhoCentralFoam;', 'solver          shockFluid;')
s = s.replace('type midPoint; axis x;', 'type lineCell; axis x;').replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;').replace('libs            (sampling);', 'libs            ("libsampling.so");')
w('system/controlDict', s)
s = fix(rd('system/fvSolution'))
s = s.replace('    U { solver', '    "U.*" { solver').replace('    e { $U;', '    "e.*" { $U;').replace('"(rho|rhoU|rhoE)"', '"(rho|rhoU|rhoE).*"')
s = s.replace('}\n// *', '}\n\nPIMPLE\n{\n    nOuterCorrectors 1;     // one pass, as rhoCentralFoam\n}\n\n// *', 1)
w('system/fvSolution', s)
w('Allrun', fix(rd('Allrun')).replace('rhoCentralFoam (Kurganov', 'foamRun -solver shockFluid (Kurganov').replace('rhoCentralFoam > log.solver', 'foamRun > log.solver'))
w('Allclean', fix(rd('Allclean')))
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
