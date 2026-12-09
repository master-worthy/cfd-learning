#!/usr/bin/env python3
"""Write the L6-P03 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L6-P03/openfoam-foundation/planeJet.

ESI: simpleFoam with two scalarTransport function objects (Sc = 1, 2) and the exact Bickley inlet profiles written by
setInlet.py. Foundation: foamRun -solver incompressibleFluid (steady) with the openfoam.org scalarTransport function object
(diffusivity constant, D = 0.01 and 0.005); setInlet.py unchanged. Same mesh, schemes, tolerances and residual controls.
Usage (repository root): python3 tools/make_l6p03_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L6-P03/openfoam-esi/planeJet')
D = os.path.join(ROOT, 'cases/L6-P03/openfoam-foundation/planeJet')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ['system/blockMeshDict', 'system/fvSchemes', 'setInlet.py'] + ['0.orig/' + f for f in os.listdir(os.path.join(ESI, '0.orig'))]:
    w(rel, fix(rd(rel)))
tp = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', tp.replace('transportModel  Newtonian;', 'viscosityModel  constant;'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     simpleFoam;', 'solver          incompressibleFluid;')
s = s[:s.index('functions')] + '''functions
{
    #includeFunc scalarTransport(s1, diffusivity=constant, D=0.01)     // passive scalar, Sc = 1
    #includeFunc scalarTransport(s2, diffusivity=constant, D=0.005)    // passive scalar, Sc = 2
}

// ************************************************************************* //
'''
w('system/controlDict', s)
w('system/fvSolution', fix(rd('system/fvSolution')).replace('SIMPLE\n{', 'PIMPLE      // steady: ddt steadyState, so these are SIMPLE iterations\n{'))
w('Allrun', '''#!/bin/sh
# L6-P03 laminar plane jet, OpenFOAM Foundation: blockMesh, exact inlet profiles (setInlet.py), foamRun (incompressibleFluid
# with two scalarTransport function objects).
cd "${0%/*}" || exit 1
rm -rf 0 && cp -r 0.orig 0
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
foamPostProcess -func writeCellCentres -time 0 > log.cc0 2>&1
python3 setInlet.py > log.setInlet
foamRun > log.solver 2>&1
touch case.foam
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0 constant/polyMesh [1-9]* log.* case.foam postProcessing\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
