#!/usr/bin/env python3
"""Write the L7-P01 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L7-P01/openfoam-foundation/pistonChannel.
Same mesh, piston motion (oscillatingDisplacement), displacementLaplacian smoothing, schemes, tolerances and outputs;
foamRun incompressibleFluid with the fvMeshMover 'mover { type motionSolver; ... }'.
Usage (repository root): python3 tools/make_l7p01_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L7-P01/openfoam-esi/pistonChannel')
D = os.path.join(ROOT, 'cases/L7-P01/openfoam-foundation/pistonChannel')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s, x=False):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
    if x: os.chmod(p, 0o755)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s)
if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/U', '0/p', '0/pointDisplacement', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
w('system/fvSolution', fix(rd('system/fvSolution')).replace('    correctPhi          yes;\n', '    correctPhi          yes;\n    correctMeshPhi      yes;    // Foundation: required entry\n'))
head = fix(rd('constant/dynamicMeshDict')).split('dynamicFvMesh')[0]
END = '\n// ************************************************************************* //\n'
w('constant/dynamicMeshDict', head + '''mover
{
    type            motionSolver;
    libs            ("libfvMotionSolvers.so");
    motionSolver    displacementLaplacian;
    diffusivity     uniform;        // tools/run_l7p01.sh: "inverseDistance (piston)" for the second variant
}
''' + END)
tp = fix(rd('constant/transportProperties')).replace('object      transportProperties', 'object      physicalProperties')
w('constant/physicalProperties', tp.replace('transportModel  Newtonian;\nnu              0.01;', 'viscosityModel  constant;\nnu              [0 2 -1 0 0 0 0] 0.01;'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('object      turbulenceProperties', 'object      momentumTransport'))
c = fix(rd('system/controlDict')).replace('application     pimpleFoam;', 'solver          incompressibleFluid;').replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;')
c = c.replace('libs            (fieldFunctionObjects);', 'libs            ("libfieldFunctionObjects.so");')
c = c.replace('        regionType      patch;\n        name            piston;', '        select          patch;\n        patch           piston;')
i = c.index('    velocityRange'); j = c.index('\n    }\n', i) + 7
vr = '''    Umax { type volFieldValue; libs ("libfieldFunctionObjects.so"); writeControl timeStep; cellZone all; fields (U); operation max; writeFields false; }
    Umin { type volFieldValue; libs ("libfieldFunctionObjects.so"); writeControl timeStep; cellZone all; fields (U); operation min; writeFields false; }
'''
c = c[:i] + vr + c[j:]
w('system/controlDict', c)
w('Allrun', '''#!/bin/sh
# L7-P01 piston in a slip channel, OpenFOAM Foundation (v13/v14): blockMesh, foamRun (incompressibleFluid) with mesh motion.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
foamRun > log.solver 2>&1
touch case.foam
# probes: postProcessing/probes/0/U and p; piston pressure: postProcessing/pistonPressure/0/surfaceFieldValue.dat
''', True)
w('Allclean', rd('Allclean'), True)
print('wrote', D)
