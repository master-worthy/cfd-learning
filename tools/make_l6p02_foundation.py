#!/usr/bin/env python3
"""Write the L6-P02 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L6-P02/openfoam-foundation/tjunction.

ESI: simpleFoam, then scalarTransportFoam on the converged flow. Foundation, the same two stages: foamRun with
incompressibleFluid (steady, system/controlDict.flow), then foamRun -solver functions with the scalarTransport function
object (D = 0.002, system/controlDict.scalar) from the converged U and phi. Same mesh, schemes, tolerances, residual controls.
Usage (repository root): python3 tools/make_l6p02_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L6-P02/openfoam-esi/tjunction')
D = os.path.join(ROOT, 'cases/L6-P02/openfoam-foundation/tjunction')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/U', '0/p', '0/T', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
tp = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', re.sub(r'\nDT[^\n]*', '', tp.replace('transportModel  Newtonian;', 'viscosityModel  constant;')))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
cd = fix(rd('system/controlDict'))
w('system/controlDict.flow', cd.replace('application     simpleFoam;', 'solver          incompressibleFluid;   // stage 1: steady flow'))
s = cd.replace('application     simpleFoam;', 'solver          functions;             // stage 2: only the function objects run on the converged flow\nsubSolver       incompressibleFluid;')
s = s.replace('endTime         10000;', 'endTime         10200;          // Allrun sets latestTime + 200')
s = s.replace('writeInterval   10000;', 'writeInterval   10200;          // Allrun sets the same value')
s = s.rstrip(); s = s[:s.rindex('// ***')] if '// ***' in s else s
s += '\nfunctions\n{\n    #includeFunc scalarTransport(T, diffusivity=constant, D=0.002)   // Sc = nu / D = 10\n}\n\n// ************************************************************************* //\n'
w('system/controlDict.scalar', s)
s = fix(rd('system/fvSolution')).replace('SIMPLE\n{', 'PIMPLE      // steady: ddt steadyState, so these are SIMPLE iterations\n{').replace('residualControl { p 1e-8; U 1e-9; T 1e-11; }', 'residualControl { p 1e-8; U 1e-9; }')
s = s.replace('    nNonOrthogonalCorrectors 0;\n', '    nNonOrthogonalCorrectors 0;\n    pRefCell        0;\n    pRefValue       0;\n', 1) if 'pRef' not in s else s
w('system/fvSolution', s)
w('Allrun', '''#!/bin/sh
# L6-P02 laminar T-junction, OpenFOAM Foundation: steady flow (incompressibleFluid), then the scalar on the converged flow
# (solver functions + scalarTransport function object, 200 iterations).
cd "${0%/*}" || exit 1
cp system/controlDict.flow system/controlDict
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
foamRun > log.flow 2>&1
t=$(ls -d [1-9]* | sort -n | tail -1)
cp 0/T "$t/T"                                   # start the scalar from the converged flow
sed "s/^endTime .*/endTime         $((t + 200));/; s/^writeInterval .*/writeInterval   $((t + 200));/" system/controlDict.scalar > system/controlDict
foamRun > log.scalar 2>&1
foamPostProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
grep "converged in" log.flow; grep "Solving for T" log.scalar | tail -1
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* log.* case.foam postProcessing system/controlDict\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
