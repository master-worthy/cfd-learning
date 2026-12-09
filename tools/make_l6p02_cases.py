#!/usr/bin/env python3
"""Write the L6-P02 OpenFOAM case: laminar T-junction mixing (2D). Main channel 1 m wide from x = -3 to 6 m; a 0.5 m wide
branch joins from below at 0 <= x <= 0.5 (from y = -2 to 0). Main inlet: 1 m/s, mass fraction of A = 0; branch inlet: 1 m/s,
mass fraction 1. nu = 0.02 m2/s (Re = 50 on the main channel), D = 0.002 m2/s (Sc = 10).
Two steps: simpleFoam for the flow, then scalarTransportFoam (T = mass fraction of A) on the converged flux phi.
Mesh factor N: cells 0.1/N m (N = 1: about 1 100 cells). Usage (repository root): python tools/make_l6p02_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L6-P02/openfoam-esi/tjunction')
TITLE = 'T-junction mixing (laminar, 2D) - CFD Learning (MWI), L6-P02'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 1;

// mesh factor N = 1: cell size 0.1 m (tools/run_l6p02.sh multiplies every count by N)

vertices
(
    (-3 0 0) (0 0 0) (0.5 0 0) (6 0 0)  (-3 1 0) (0 1 0) (0.5 1 0) (6 1 0)  (0 -2 0) (0.5 -2 0)
    (-3 0 0.1) (0 0 0.1) (0.5 0 0.1) (6 0 0.1)  (-3 1 0.1) (0 1 0.1) (0.5 1 0.1) (6 1 0.1)  (0 -2 0.1) (0.5 -2 0.1)
);

blocks
(
    hex (0 1 5 4 10 11 15 14)  (30  10 1) simpleGrading (1 1 1)   // main, upstream
    hex (1 2 6 5 11 12 16 15)  (5 10 1) simpleGrading (1 1 1)   // junction
    hex (2 3 7 6 12 13 17 16)  (55 10 1) simpleGrading (1 1 1)   // main, downstream
    hex (8 9 2 1 18 19 12 11)  (5 20 1) simpleGrading (1 1 1)   // branch
);

boundary
(
    inletMain    { type patch; faces ( (0 10 14 4) ); }
    inletBranch  { type patch; faces ( (8 9 19 18) ); }
    outlet       { type patch; faces ( (3 7 17 13) ); }
    walls        { type wall;  faces ( (0 1 11 10) (2 3 13 12) (4 14 15 5) (5 15 16 6) (6 16 17 7) (8 18 11 1) (9 2 12 19) ); }
);

defaultPatch { name frontAndBack; type empty; }
'''


def fld(dims, init, im, ib, out, wall):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inletMain    {{ {im} }}
    inletBranch  {{ {ib} }}
    outlet       {{ {out} }}
    walls        {{ {wall} }}
    frontAndBack {{ type empty; }}
}}
'''


SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,T)      bounded Gauss linearUpwind grad(T);
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.01; }
    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }
    T { solver PBiCGStab; preconditioner DILU; tolerance 1e-13; relTol 0; }
}

SIMPLE
{
    consistent      yes;
    nNonOrthogonalCorrectors 0;
    residualControl { p 1e-8; U 1e-9; T 1e-11; }
}

relaxationFactors { equations { U 0.9; } }
'''

CONTROL = '''application     simpleFoam;

startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         10000;
deltaT          1;
writeControl    timeStep;
writeInterval   10000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''

ALLRUN = '''#!/bin/sh
# L6-P02 T-junction, OpenFOAM ESI: simpleFoam for the flow, then scalarTransportFoam for the mass fraction T on the same flux.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
simpleFoam > log.simpleFoam 2>&1
t=$(foamListTimes -latestTime 2>/dev/null | tail -1)
cp 0/T "$t/T"                                   # start the scalar from the converged flow
scalarTransportFoam > log.scalarTransportFoam 2>&1   # startFrom latestTime: reads U and phi of the flow
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
grep "converged in" log.simpleFoam log.scalarTransportFoam
# outlet averages (mass-weighted and area-weighted) from the written phi, T and face centres: tools/plot_l6p02.py
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type fixedValue; value uniform (1 0 0);', 'type fixedValue; value uniform (0 1 0);', 'type zeroGradient;', 'type noSlip;') + END)
    write(f'{d}/0/p', h('volScalarField', '0', 'p') + fld('[0 2 -2 0 0 0 0]', '0', 'type zeroGradient;', 'type zeroGradient;', 'type fixedValue; value uniform 0;', 'type zeroGradient;') + END)
    write(f'{d}/0/T', h('volScalarField', '0', 'T') + fld('[0 0 0 0 0 0 0]', '0', 'type fixedValue; value uniform 0;', 'type fixedValue; value uniform 1;', 'type zeroGradient;', 'type zeroGradient;') + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + 'transportModel  Newtonian;\n\nnu              0.02;     // Re = U W / nu = 50 on the main channel\nDT              0.002;    // binary diffusion coefficient: Sc = nu / D = 10\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L6-P02 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
