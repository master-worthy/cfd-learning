#!/usr/bin/env python3
"""Write the L4-P03 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L4-P03/openfoam-foundation/wedge.

ESI: rhoCentralFoam. Foundation: foamRun -solver shockFluid with the same Kurganov scheme and vanLeer reconstruction, one
PIMPLE outer pass. Same mesh, inflow state, gas, maxCo, end time and ramp-pressure function object.
Usage (repository root): python3 tools/make_l4p03_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L4-P03/openfoam-esi/wedge')
D = os.path.join(ROOT, 'cases/L4-P03/openfoam-foundation/wedge')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/T', '0/U', '0/p', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
w('constant/physicalProperties', fix(rd('constant/thermophysicalProperties')).replace('object      thermophysicalProperties;', 'object      physicalProperties;').replace('Hf 0;', 'hf 0;'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     rhoCentralFoam;', 'solver          shockFluid;')
s = s.replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;').replace('libs            (fieldFunctionObjects);', 'libs            ("libfieldFunctionObjects.so");')
s = s.replace('        regionType      patch;\n        name            ramp;\n', '        select          patch;\n        patch           ramp;\n')
w('system/controlDict', s)
s = fix(rd('system/fvSolution'))
s = s.replace('    U { solver', '    "U.*" { solver').replace('    e { $U;', '    "e.*" { $U;').replace('"(rho|rhoU|rhoE)"', '"(rho|rhoU|rhoE).*"')
s = s.replace('}\n// *', '}\n\nPIMPLE\n{\n    nOuterCorrectors 1;     // one pass, as rhoCentralFoam\n}\n\n// *', 1)
w('system/fvSolution', s)
w('Allrun', fix(rd('Allrun')).replace('rhoCentralFoam > log.solver', 'foamRun > log.solver').replace('postProcess -func', 'foamPostProcess -func').replace('rhoCentralFoam', 'foamRun -solver shockFluid'))
w('Allclean', fix(rd('Allclean')))
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
