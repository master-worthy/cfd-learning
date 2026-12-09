#!/usr/bin/env python3
"""Write the L6-P01 OpenFOAM case: two streams mixing by binary diffusion in a 2D channel, plug flow, scalarTransportFoam (ESI).

H = 1 m, L = 50 m, uniform U = 1 m/s (slip walls), D = 0.01 m2/s (Pe = 100). Inlet mass fraction of A: 1 for y < 0.5, 0 above.
scalarTransportFoam always names its scalar T: here T is the mass fraction of species A.
Usage (repository root): python tools/make_l6p01_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L6-P01/openfoam-esi/mixing')
NX, NY = 1000, 40
TITLE = 'Binary diffusion of two streams in a channel - CFD Learning (MWI), L6-P01'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = f'''scale 1;

vertices ( (0 0 0) (50 0 0) (50 1 0) (0 1 0)  (0 0 0.1) (50 0 0.1) (50 1 0.1) (0 1 0.1) );

blocks   ( hex (0 1 2 3 4 5 6 7) ({NX} {NY} 1) simpleGrading (1 1 1) );   // NY even: a face line sits exactly at y = 0.5

boundary
(
    inlet        {{ type patch; faces ( (0 4 7 3) ); }}
    outlet       {{ type patch; faces ( (1 2 6 5) ); }}
    walls        {{ type wall;  faces ( (0 1 5 4) (3 7 6 2) ); }}
    frontAndBack {{ type empty; faces ( (0 3 2 1) (4 5 6 7) ); }}
);
'''


def fld(dims, init, inlet, outlet, walls):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inlet        {{ {inlet} }}
    outlet       {{ {outlet} }}
    walls        {{ {walls} }}   // impermeable walls: zero gradient of T (zero diffusive flux); slip for U
    frontAndBack {{ type empty; }}
}}
'''


SETB = '''inletSplit
{
    field   T;

    expressions
    (
        {
            patch      inlet;
            target     value;
            expression #{ (pos().y() < 0.5) ? 1 : 0 #};   // species A enters in the lower half only
        }
    );
}
'''

SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,T) bounded Gauss linearUpwind grad(T); }
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    T { solver PBiCGStab; preconditioner DILU; tolerance 1e-13; relTol 0; maxIter 10000; }
}

SIMPLE { nNonOrthogonalCorrectors 0; residualControl { T 1e-10; } }
'''

CONTROL = '''application     scalarTransportFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         500;
deltaT          1;
writeControl    timeStep;
writeInterval   500;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{
    wallLine
    {
        type            sets;
        libs            (sampling);
        writeControl    writeTime;
        interpolationScheme cellPatchConstrained;
        setFormat       raw;
        fields          (T);
        sets { lowerWall { type face; axis x; start (0 1e-6 0.05); end (50 1e-6 0.05); } }
    }
}
'''

ALLRUN = '''#!/bin/sh
# L6-P01 two-stream mixing by diffusion, OpenFOAM ESI: uniform velocity, steady scalarTransportFoam (T = mass fraction of A).
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
setExprBoundaryFields > log.setExprBoundaryFields 2>&1
scalarTransportFoam > log.solver 2>&1
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
grep "converged in" log.solver
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(1 0 0)', 'type fixedValue; value uniform (1 0 0);', 'type zeroGradient;', 'type slip;') + END)
    write(f'{d}/0/T', h('volScalarField', '0', 'T') + fld('[0 0 0 0 0 0 0]', '0.5', 'type fixedValue; value uniform 0;', 'type zeroGradient;', 'type zeroGradient;') + END)
    write(f'{d}/system/setExprBoundaryFieldsDict', h('dictionary', 'system', 'setExprBoundaryFieldsDict') + SETB + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + 'DT              0.01;   // binary diffusion coefficient D: Pe = U H / D = 100\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L6-P01 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
