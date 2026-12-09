#!/usr/bin/env python3
"""Write the L6-P01 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L6-P01/openfoam-foundation/mixing.

ESI: scalarTransportFoam on a fixed uniform velocity, inlet split set by setExprBoundaryFields. Foundation: foamRun -solver
functions with subSolver incompressibleFluid (U is read, not solved) and the scalarTransport function object (D = 0.01).
The inlet split is a fixedProfile squarePulse in y (T = 1 for 0 <= y < 0.5, else 0), so it needs no field setting.
Steady (ddt steadyState), 60 outer iterations (the residual falls below 1e-13; no residualControl for a function object).
Usage (repository root): python3 tools/make_l6p01_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L6-P01/openfoam-esi/mixing')
D = os.path.join(ROOT, 'cases/L6-P01/openfoam-foundation/mixing')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/U', 'system/fvSchemes'):
    w(rel, fix(rd(rel)))
w('0/T', fix(rd('0/T')).replace('inlet        { type fixedValue; value uniform 0; }',
  'inlet        { type fixedProfile; profile squarePulse; start 0; duration 0.5; direction (0 1 0); origin 0; }   // species A in the lower half only'))
w('0/p', fix(rd('0/U')).replace('volVectorField', 'volScalarField').replace('object      U;', 'object      p;').replace('[0 1 -1 0 0 0 0]', '[0 2 -2 0 0 0 0]')
  .replace('internalField   uniform (1 0 0);', 'internalField   uniform 0;')
  .replace('inlet        { type fixedValue; value uniform (1 0 0); }', 'inlet        { type zeroGradient; }')
  .replace('outlet       { type zeroGradient; }', 'outlet       { type fixedValue; value uniform 0; }').replace('walls        { type slip; }', 'walls        { type zeroGradient; }'))
tp = fix(rd('constant/transportProperties')).replace('object      transportProperties;', 'object      physicalProperties;')
w('constant/physicalProperties', tp[:tp.index('DT')] + 'viscosityModel  constant;\n\nnu              1;      // not used: the velocity is not solved\n')
w('constant/momentumTransport', tp[:tp.index('FoamFile')] + 'FoamFile\n{\n    format      ascii;\n    class       dictionary;\n    location    "constant";\n    object      momentumTransport;\n}\n\nsimulationType  laminar;\n')
s = fix(rd('system/controlDict')).replace('application     scalarTransportFoam;', 'solver          functions;      // only the function objects run\nsubSolver       incompressibleFluid;')
s = re.sub(r'endTime         500;[^\n]*', 'endTime         60;             // steady outer iterations (linearUpwind is deferred); ESI converged to 1e-10 in 22-28', s).replace('writeInterval   500;', 'writeInterval   60;')
s = s.replace('libs            (sampling);', 'libs            ("libsampling.so");').replace('type face; axis x;', 'type lineFace; axis x;')
s = s.replace('functions\n{\n', 'functions\n{\n    #includeFunc scalarTransport(T, diffusivity=constant, D=0.01)   // Pe = U H / D = 100\n\n', 1)
w('system/controlDict', s)
s = fix(rd('system/fvSolution')).replace('SIMPLE { nNonOrthogonalCorrectors 0; residualControl { T 1e-10; } }', 'PIMPLE { pRefCell 0; pRefValue 0; }     // required by the sub-solver; nothing is solved')
w('system/fvSolution', s)
w('Allrun', fix(rd('Allrun')).replace('setExprBoundaryFields > log.setExprBoundaryFields 2>&1\n', '').replace('scalarTransportFoam > log.solver', 'foamRun > log.solver')
  .replace('postProcess -func', 'foamPostProcess -func').replace('grep "converged in" log.solver', 'grep "Solving for T" log.solver | tail -1'))
w('Allclean', fix(rd('Allclean')))
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
