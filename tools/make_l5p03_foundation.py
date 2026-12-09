#!/usr/bin/env python3
"""Write the L5-P03 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L5-P03/openfoam-foundation/settling.

ESI: icoUncoupledKinematicParcelFoam (still water, one particle, one-way). Foundation: foamRun -solver functions with
subSolver incompressibleFluid (the water field is read, not solved) and the 'particles' function object, which tracks an
uncoupled cloud from constant/cloudProperties. Same particle (10 um, 2500 kg/m3), drag, gravity, time steps, end time.
Usage (repository root): python3 tools/make_l5p03_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L5-P03/openfoam-esi/settling')
D = os.path.join(ROOT, 'cases/L5-P03/openfoam-foundation/settling')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/U', 'constant/g', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
w('system/fvSolution', fix(rd('system/fvSolution')).replace('solvers {}', 'solvers {}\n\nPIMPLE { pRefCell 0; pRefValue 0; }     // required by the subSolver; nothing is solved'))
w('constant/cloudPositions', fix(rd('constant/kinematicCloudPositions')).replace('kinematicCloudPositions', 'cloudPositions'))
s = fix(rd('constant/kinematicCloudProperties')).replace('kinematicCloudProperties', 'cloudProperties')
s = s.replace('"kinematicCloudPositions"', '"cloudPositions"')
s = s.replace('fixedValueDistribution { value 1e-5; }', 'value       1e-5;').replace('parcelBasisType fixed;', 'uniformParcelSize nParticle;   // one particle per parcel (ESI: parcelBasisType fixed)')
s = s.replace('\nsolution\n', '\ntype            cloud;          // kinematic parcels (ESI: the kinematicCloud of the solver)\n\nsolution\n', 1)
w('constant/cloudProperties', s)
tp = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', tp.replace('transportModel  Newtonian;', 'viscosityModel  constant;').replace('rhoInf          1000;     // water density', 'rho             1000;     // water density'))
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     icoUncoupledKinematicParcelFoam;',
    'solver          functions;           // only the function objects run; the water is not solved\nsubSolver       incompressibleFluid;')
s = s.rstrip()
s = s[:s.rindex('// ***')] if '// ***' in s else s
s += '\nfunctions\n{\n    particles\n    {\n        type            particles;\n        libs            ("liblagrangianFunctionObjects.so");\n    }\n}\n\n// ************************************************************************* //\n'
w('system/controlDict', s)
w('0/p', fix(rd('0/U')).replace('volVectorField', 'volScalarField').replace('object      U;', 'object      p;').replace('[0 1 -1 0 0 0 0]', '[0 2 -2 0 0 0 0]').replace('uniform (0 0 0)', 'uniform 0').replace('type noSlip;', 'type zeroGradient;'))
w('Allrun', fix(rd('Allrun')).replace('icoUncoupledKinematicParcelFoam > log.solver', 'foamRun > log.solver').replace('icoUncoupledKinematicParcelFoam', 'foamRun (solver functions, particles function object)').replace('lagrangian/kinematicCloud/U', 'lagrangian/cloud/U'))
w('Allclean', fix(rd('Allclean')))
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
