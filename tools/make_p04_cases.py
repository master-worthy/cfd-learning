#!/usr/bin/env python3
"""Write the L1-P04 OpenFOAM cases (laminar flat plate, Blasius) and the Fluent mesh.

U = 1 m/s, rho = 1, mu = nu = 1e-4, plate 0 <= x <= 1 m (Re_L = 1e4), upstream run-in -0.25 <= x < 0 (symmetry),
domain height 0.3 m (about 6 boundary-layer thicknesses at the trailing edge).
Two blocks: run-in and plate; cells cluster at the leading edge and the wall.
Usage (repository root): python tools/make_p04_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, FV_SCHEMES, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L1-P04')
X0, L, H = -0.25, 1.0, 0.3
MESH = dict(nx1=20, nx2=80, ny=50)            # medium mesh; tools/run_p04.sh scales it by 1/2 and 2
GX1, GX2, GY = 0.25, 4.0, 20.0                # simpleGrading: run-in shrinks towards x = 0, plate grows downstream, wall-normal growth
TITLE = 'Laminar flat plate (Blasius) - CFD Learning (MWI), L1-P04'
STATIONS = (0.25, 0.5, 0.8)


def h(fl, cls, loc, obj):
    return head(fl, cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def block_mesh(fl, m=MESH):
    return f'''{'scale' if fl == 'esi' else 'convertToMeters'} 1;

vertices
(
    ({X0:g} 0 0) (0 0 0) ({L:g} 0 0) ({L:g} {H:g} 0) (0 {H:g} 0) ({X0:g} {H:g} 0)
    ({X0:g} 0 0.01) (0 0 0.01) ({L:g} 0 0.01) ({L:g} {H:g} 0.01) (0 {H:g} 0.01) ({X0:g} {H:g} 0.01)
);

blocks
(
    hex (0 1 4 5 6 7 10 11) ({m['nx1']} {m['ny']} 1) simpleGrading ({GX1:g} {GY:g} 1)   // run-in
    hex (1 2 3 4 7 8 9 10) ({m['nx2']} {m['ny']} 1) simpleGrading ({GX2:g} {GY:g} 1)   // plate
);

boundary
(
    inlet        {{ type patch;         faces ( (0 6 11 5) ); }}
    outlet       {{ type patch;         faces ( (2 3 9 8) ); }}
    top          {{ type patch;         faces ( (5 11 10 4) (4 10 9 3) ); }}
    runin        {{ type symmetryPlane; faces ( (0 1 7 6) ); }}
    plate        {{ type wall;          faces ( (1 2 8 7) ); }}
    frontAndBack {{ type empty;         faces ( (0 5 4 1) (1 4 3 2) (6 7 10 11) (7 8 9 10) ); }}
);
'''


U0 = '''dimensions      [0 1 -1 0 0 0 0];

internalField   uniform (1 0 0);

boundaryField
{
    inlet        { type fixedValue; value uniform (1 0 0); }
    outlet       { type zeroGradient; }
    top          { type zeroGradient; }      // fluid pushed up by the boundary layer leaves here
    runin        { type symmetryPlane; }
    plate        { type noSlip; }
    frontAndBack { type empty; }
}
'''
P0 = '''dimensions      [0 2 -2 0 0 0 0];

internalField   uniform 0;

boundaryField
{
    inlet        { type zeroGradient; }
    outlet       { type fixedValue; value uniform 0; }
    top          { type fixedValue; value uniform 0; }
    runin        { type symmetryPlane; }
    plate        { type zeroGradient; }
    frontAndBack { type empty; }
}
'''


def fv_solution(fl):
    pcorr = '    pcorr { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }\n' if fl == 'foundation' else ''
    return f'''solvers
{{
    p {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.05; }}
{pcorr}    U {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }}
}}

SIMPLE
{{
    consistent      yes;      // SIMPLEC
    nNonOrthogonalCorrectors 0;
    residualControl {{ p 1e-6; U 1e-7; }}
}}

relaxationFactors {{ equations {{ U 0.9; }} }}
'''


def control(fl):
    app = 'application     simpleFoam;' if fl == 'esi' else 'solver          incompressibleFluid;'
    return f'''{app}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         20000;     // max SIMPLE iterations; residualControl stops earlier
deltaT          1;
writeControl    timeStep;
writeInterval   20000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''


def sample_lines():
    sets = ''.join(f'''    x{int(x*100):03d}      // u(y) at x = {x:g} m
    {{
        type        uniform;
        axis        y;
        start       ({x:g} 0 0.005);
        end         ({x:g} 0.1 0.005);
        nPoints     201;
    }}
''' for x in STATIONS)
    return f'''type                sets;
libs                (sampling);
interpolationScheme cellPoint;
setFormat           raw;
fields              (U);

sets
{{
{sets}}}
'''


def allrun(fl):
    if fl == 'esi':
        solve, log = 'simpleFoam > log.simpleFoam 2>&1', 'log.simpleFoam'
        post = ('postProcess -func sampleLines -latestTime > log.sample 2>&1\n'
                'simpleFoam -postProcess -func wallShearStress -latestTime > log.wallShearStress 2>&1\n'
                'postProcess -func writeCellCentres -latestTime > log.writeCellCentres 2>&1')
    else:
        solve, log = 'foamRun > log.foamRun 2>&1', 'log.foamRun'
        post = '\n'.join(f'foamPostProcess -func "graphUniform(start=({x:g} 0 0.005), end=({x:g} 0.1 0.005), nPoints=201, fields=(U))" -latestTime > log.graph{i} 2>&1' for i, x in enumerate(STATIONS)) + \
               '\nfoamPostProcess -solver incompressibleFluid -func wallShearStress -latestTime > log.wallShearStress 2>&1\nfoamPostProcess -func writeCellCentres -latestTime > log.writeCellCentres 2>&1'
    return f'''#!/bin/sh
# L1-P04 flat plate: OpenFOAM {"ESI (openfoam.com)" if fl == "esi" else "Foundation (openfoam.org v13/v14)"} syntax.
cd "${{0%/*}}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
{solve}
{post}
touch case.foam
grep "converged in" {log} || echo "Not converged within endTime - check {log}"
'''


def main():
    for fl in ('esi', 'foundation'):
        d = os.path.join(OUT, f'openfoam-{fl}', 'flatPlate')
        write(f'{d}/system/blockMeshDict', h(fl, 'dictionary', 'system', 'blockMeshDict') + block_mesh(fl) + END)
        write(f'{d}/0/U', h(fl, 'volVectorField', '0', 'U') + U0 + END)
        write(f'{d}/0/p', h(fl, 'volScalarField', '0', 'p') + P0 + END)
        write(f'{d}/system/fvSchemes', h(fl, 'dictionary', 'system', 'fvSchemes') + FV_SCHEMES + END)
        write(f'{d}/system/fvSolution', h(fl, 'dictionary', 'system', 'fvSolution') + fv_solution(fl) + END)
        write(f'{d}/system/controlDict', h(fl, 'dictionary', 'system', 'controlDict') + control(fl) + END)
        if fl == 'esi':
            write(f'{d}/system/sampleLines', h(fl, 'dictionary', 'system', 'sampleLines') + sample_lines() + END)
            write(f'{d}/constant/transportProperties', h(fl, 'dictionary', 'constant', 'transportProperties') + 'transportModel  Newtonian;\n\nnu              1e-4;     // Re_L = U L / nu = 1e4\n' + END)
            write(f'{d}/constant/turbulenceProperties', h(fl, 'dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
        else:
            write(f'{d}/constant/physicalProperties', h(fl, 'dictionary', 'constant', 'physicalProperties') + 'viscosityModel  constant;\n\nnu              1e-4;     // Re_L = U L / nu = 1e4\n' + END)
            write(f'{d}/constant/momentumTransport', h(fl, 'dictionary', 'constant', 'momentumTransport') + 'simulationType  laminar;\n' + END)
        write(f'{d}/Allrun', allrun(fl)); os.chmod(f'{d}/Allrun', 0o755)
        write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L1-P04 (OpenFOAM)')


if __name__ == '__main__':
    main()
