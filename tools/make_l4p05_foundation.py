#!/usr/bin/env python3
"""Write the L4-P05 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L4-P05/openfoam-foundation/slidingCouette.

ESI: pimpleFoam, cyclicAMI between the rotor and stator rings, solidBody rotation of the rotor zone. Foundation has no
cyclicAMI: the two interface patches are written as plain patches and joined by createNonConformalCouples (a
nonConformalCyclic coupling); the rotor moves with the fvMeshMover 'mover { type motionSolver; ... solidBody }'.
Same mesh, rotation, time step, schemes, tolerances and torque function object.
Usage (repository root): python3 tools/make_l4p05_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L4-P05/openfoam-esi/slidingCouette')
D = os.path.join(ROOT, 'cases/L4-P05/openfoam-foundation/slidingCouette')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14').replace('Sliding mesh (AMI)', 'Sliding mesh (non-conformal coupling)')

def cons(t): return t.replace('boundaryField\n{\n', 'boundaryField\n{\n    #includeEtc "caseDicts/setConstraintTypes"   // nonConformalCyclic patches made by createNonConformalCouples\n', 1)
if os.path.isdir(D): shutil.rmtree(D)
s = fix(rd('system/blockMeshDict'))
s = s.replace('AMI1         { type cyclicAMI; neighbourPatch AMI2; transform noOrdering;', 'AMI1         { type patch;')
s = s.replace('AMI2         { type cyclicAMI; neighbourPatch AMI1; transform noOrdering;', 'AMI2         { type patch;')
w('system/blockMeshDict', s)
w('0/U', cons(fix(rd('0/U')).replace('"AMI.*"      { type cyclicAMI; value $internalField; }', '"AMI.*"      { type movingWallSlipVelocity; value $internalField; }   // only where the rings do not overlap (nowhere here)')))
w('0/p', cons(fix(rd('0/p')).replace('"AMI.*"      { type cyclicAMI; value $internalField; }', '"AMI.*"      { type zeroGradient; }')))
w('system/fvSchemes', fix(rd('system/fvSchemes')))
w('system/fvSolution', fix(rd('system/fvSolution')).replace('    correctPhi          yes;\n', '    correctPhi          yes;\n    correctMeshPhi      no;     // Foundation: required entry (no mesh-flux correction for a solid-body rotation)\n'))
dm = rd('constant/dynamicMeshDict')
head = fix(dm).split('dynamicFvMesh')[0]
body = re.search(r'motionSolver\s+solidBody;.*?omega\s+[^;]+;[^\n]*', dm, re.S).group(0)
w('constant/dynamicMeshDict', head + 'mover\n{\n    type            motionSolver;\n    libs            ("libfvMotionSolvers.so");\n    ' +
  body.replace('\n', '\n    ') + '\n}\n\n// ************************************************************************* //\n')
s = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', s.replace('transportModel  Newtonian;', 'viscosityModel  constant;'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     pimpleFoam;', 'solver          incompressibleFluid;').replace('libs            (forces);', 'libs            ("libforces.so");')
w('system/controlDict', s.replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;'))
w('Allrun', '''#!/bin/sh
# L4-P05 sliding mesh in circular Couette flow, OpenFOAM Foundation: blockMesh, createNonConformalCouples, foamRun (incompressibleFluid).
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
createNonConformalCouples -overwrite AMI1 AMI2 > log.createNonConformalCouples 2>&1
checkMesh > log.checkMesh 2>&1
foamRun > log.solver 2>&1
foamPostProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* 0.[0-9]* log.* case.foam postProcessing\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
