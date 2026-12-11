#!/usr/bin/env python3
"""Write the L12-P01 OpenFOAM cases (ESI and Foundation): air through a packed-bed plug in a slip-walled channel.
Channel 0 <= x <= 1 m, height 0.1 m, porous cell zone 0.4 <= x <= 0.6 m (named block "porous" in blockMesh).
Darcy-Forchheimer coefficients from the Ergun equation (Dp = 2 mm, porosity 0.4): d = 1/alpha = 2.109375e8 1/m2,
f = C2 = 16406.25 1/m. Air rho = 1.225 kg/m3, mu = 1.7894e-5 Pa s (nu = 1.460735e-5 m2/s). Inlet U = 0.5 m/s (set by sed for 2 m/s).
Usage (repository root): python3 tools/make_l12p01_cases.py"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE = 'Packed-bed porous plug - CFD Learning (MWI), L12-P01'
D, F, NU = 2.109375e8, 16406.25, 1.7894e-5 / 1.225
def hdr(fork, cls, loc, obj):
    ver, site = ('v2412', 'www.openfoam.com') if fork == 'esi' else ('13', 'openfoam.org')
    return (f'/*--------------------------------*- C++ -*----------------------------------*\\\n  {TITLE}\n'
            f'  OpenFOAM {ver} ({site})\n\\*---------------------------------------------------------------------------*/\n'
            f'FoamFile\n{{\n    format      ascii;\n    class       {cls};\n    location    "{loc}";\n    object      {obj};\n}}\n\n')
def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(txt)
BM = '''// Three blocks along x; the middle one is the porous cell zone. nx is the cell count of the porous block
// (the upstream and downstream blocks get nxx = 2 nx each), so 50 cells in all for nx = 10.
nx 10;
vertices
(
    (0 0 0) (0.4 0 0) (0.6 0 0) (1 0 0) (0 0.1 0) (0.4 0.1 0) (0.6 0.1 0) (1 0.1 0)
    (0 0 0.01) (0.4 0 0.01) (0.6 0 0.01) (1 0 0.01) (0 0.1 0.01) (0.4 0.1 0.01) (0.6 0.1 0.01) (1 0.1 0.01)
);
nxx 20;      // keep nxx = 2 nx
blocks
(
    hex (0 1 5 4 8 9 13 12) upstream   ($nxx 1 1) simpleGrading (1 1 1)
    hex (1 2 6 5 9 10 14 13) porous    ($nx 1 1) simpleGrading (1 1 1)
    hex (2 3 7 6 10 11 15 14) downstream ($nxx 1 1) simpleGrading (1 1 1)
);
boundary
(
    inlet        { type patch; faces ((0 8 12 4)); }
    outlet       { type patch; faces ((3 7 15 11)); }
    walls        { type wall;  faces ((0 1 9 8) (1 2 10 9) (2 3 11 10) (4 12 13 5) (5 13 14 6) (6 14 15 7)); }
    frontAndBack { type empty; faces ((0 4 5 1) (1 5 6 2) (2 6 7 3) (8 9 13 12) (9 10 14 13) (10 11 15 14)); }
);
'''
def fields(fork):
    return {
    'U': hdr(fork, 'volVectorField', '0', 'U') + '''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0.5 0 0);
boundaryField
{
    inlet        { type fixedValue; value uniform (0.5 0 0); }   // superficial velocity
    outlet       { type zeroGradient; }
    walls        { type slip; }                                // no wall friction: the flow stays a plug
    frontAndBack { type empty; }
}
''',
    'p': hdr(fork, 'volScalarField', '0', 'p') + '''dimensions      [0 2 -2 0 0 0 0];   // kinematic pressure p/rho
internalField   uniform 0;
boundaryField
{
    inlet        { type zeroGradient; }
    outlet       { type fixedValue; value uniform 0; }
    walls        { type zeroGradient; }
    frontAndBack { type empty; }
}
'''}
POR_ESI = f'''porousPlug
{{
    type            explicitPorositySource;
    explicitPorositySourceCoeffs
    {{
        type            DarcyForchheimer;
        selectionMode   cellZone;
        cellZone        porous;
        DarcyForchheimerCoeffs
        {{
            d   d [0 -2 0 0 0 0 0] ({D!r} {D!r} {D!r});   // 1/alpha from Ergun (isotropic bed)
            f   f [0 -1 0 0 0 0 0] ({F!r} {F!r} {F!r});   // C2 from Ergun
            coordinateSystem
            {{
                origin  (0 0 0);
                e1      (1 0 0);
                e2      (0 1 0);
            }}
        }}
    }}
}}
'''
POR_FND = f'''porousPlug
{{
    type            porosityForce;
    porosityForceCoeffs
    {{
        cellZone        porous;
        type            DarcyForchheimer;
        d   ({D!r} {D!r} {D!r});   // 1/alpha from Ergun (isotropic bed)
        f   ({F!r} {F!r} {F!r});   // C2 from Ergun
        coordinateSystem
        {{
            type    cartesian;
            origin  (0 0 0);
            coordinateRotation {{ type axesRotation; e1 (1 0 0); e2 (0 1 0); }}
        }}
    }}
}}
'''
def control(fork):
    app = 'application     simpleFoam;' if fork == 'esi' else 'solver          incompressibleFluid;'
    libs = '(fieldFunctionObjects)' if fork == 'esi' else '("libfieldFunctionObjects.so")'
    sel = 'regionType      patch;\n        name            inlet;' if fork == 'esi' else 'select          patch;\n        patch           inlet;'
    return hdr(fork, 'dictionary', 'system', 'controlDict') + f'''{app}
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         5000;      // stops earlier on residualControl (fvSolution)
deltaT          1;
writeControl    timeStep;
writeInterval   5000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
functions
{{
    inletPressure      // kinematic inlet pressure; the outlet is at 0, so this times rho is the plug's pressure drop
    {{
        type            surfaceFieldValue;
        libs            {libs};
        writeControl    timeStep;
        writeInterval   10;
        log             false;
        {sel}
        operation       areaAverage;
        fields          (p);
        writeFields     false;
    }}
}}
'''
SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''
SOLN = '''solvers
{
    p     { solver GAMG; smoother GaussSeidel; tolerance 1e-12; relTol 0.05; }
    pcorr { solver GAMG; smoother GaussSeidel; tolerance 1e-12; relTol 0; }
    U     { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-14; relTol 0.1; }
}
SIMPLE
{
    consistent      yes;      // SIMPLEC
    nNonOrthogonalCorrectors 0;
    residualControl { p 1e-9; U 1e-11; }
}
relaxationFactors
{
    equations { U 0.9; }
}
'''
for fork in ('esi', 'foundation'):
    d = os.path.join(ROOT, f'cases/L12-P01/openfoam-{fork}/porousPlug')
    for k, v in fields(fork).items(): w(f'{d}/0/{k}', v)
    if fork == 'esi':
        w(f'{d}/constant/transportProperties', hdr(fork, 'dictionary', 'constant', 'transportProperties') + f'transportModel  Newtonian;\nnu              {NU:.7g};   // mu/rho = 1.7894e-5/1.225 [m2/s]\n')
        w(f'{d}/constant/turbulenceProperties', hdr(fork, 'dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n')
        w(f'{d}/system/fvOptions', hdr(fork, 'dictionary', 'system', 'fvOptions') + POR_ESI)
    else:
        w(f'{d}/constant/physicalProperties', hdr(fork, 'dictionary', 'constant', 'physicalProperties') + f'viscosityModel  constant;\nnu              {NU:.7g};   // mu/rho = 1.7894e-5/1.225 [m2/s]\n')
        w(f'{d}/constant/momentumTransport', hdr(fork, 'dictionary', 'constant', 'momentumTransport') + 'simulationType  laminar;\n')
        w(f'{d}/constant/fvModels', hdr(fork, 'dictionary', 'constant', 'fvModels') + POR_FND)
    w(f'{d}/system/blockMeshDict', hdr(fork, 'dictionary', 'system', 'blockMeshDict') + BM)
    w(f'{d}/system/controlDict', control(fork))
    w(f'{d}/system/fvSchemes', hdr(fork, 'dictionary', 'system', 'fvSchemes') + SCHEMES)
    w(f'{d}/system/fvSolution', hdr(fork, 'dictionary', 'system', 'fvSolution') + SOLN)
    solver = 'simpleFoam' if fork == 'esi' else 'foamRun'
    pp = 'postProcess' if fork == 'esi' else 'foamPostProcess'
    w(f'{d}/Allrun', f'''#!/bin/sh
# L12-P01 packed-bed porous plug, OpenFOAM {'ESI' if fork == 'esi' else 'Foundation (openfoam.org) v13'}.
cd "${{0%/*}}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
{solver} > log.solver 2>&1
{pp} -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
tail -1 postProcessing/inletPressure/0/surfaceFieldValue.dat   # kinematic dp; times 1.225 gives Pa
''')
    w(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n')
    os.chmod(f'{d}/Allrun', 0o755); os.chmod(f'{d}/Allclean', 0o755)
print('written')
