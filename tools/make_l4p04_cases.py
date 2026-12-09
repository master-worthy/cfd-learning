#!/usr/bin/env python3
"""Write the L4-P04 OpenFOAM case: laminar circular Couette flow between a rotating inner cylinder and a fixed outer one.

R1 = 0.5 m, R2 = 1 m, inner wall Omega = 1 rad/s, outer wall at rest, nu = 0.05 m2/s, rho = 1: Re = Omega R1 (R2 - R1)/nu = 5.
2D planar annulus (four 90-degree blocks with arc edges), simpleFoam, laminar. The exact solution is u_theta = A r + B/r.
Usage (repository root): python tools/make_l4p04_cases.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L4-P04/openfoam-esi/couette')
R1, R2, NU = 0.5, 1.0, 0.05
NT, NR = 24, 20      # cells per 90-degree block round, cells across the gap
TITLE = 'Circular Couette flow (Taylor-Couette, laminar) - CFD Learning (MWI), L4-P04'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def bm():
    c = math.cos(math.pi / 4)
    v = []
    for z in (0, 0.1):
        for k in range(4):                   # inner then outer vertex at angles 0, 90, 180, 270 deg
            a = k * math.pi / 2
            v.append(f'({R1 * math.cos(a):.10f} {R1 * math.sin(a):.10f} {z})')
            v.append(f'({R2 * math.cos(a):.10f} {R2 * math.sin(a):.10f} {z})')
    # vertex index: z-plane (0 or 8) + 2*k + (0 inner, 1 outer)
    blocks, edges, inner, outer, fb = [], [], [], [], []
    for k in range(4):
        k2 = (k + 1) % 4
        i0, o0, i1, o1 = 2 * k, 2 * k + 1, 2 * k2, 2 * k2 + 1
        blocks.append(f'    hex ({i0} {o0} {o1} {i1} {i0 + 8} {o0 + 8} {o1 + 8} {i1 + 8}) (NR NT 1) simpleGrading (1 1 1)'.replace('NR', '$nr').replace('NT', '$nt'))
        am = k * math.pi / 2 + math.pi / 4
        for z, off in ((0, 0), (0.1, 8)):
            edges.append(f'    arc {i0 + off} {i1 + off} ({R1 * math.cos(am):.10f} {R1 * math.sin(am):.10f} {z})')
            edges.append(f'    arc {o0 + off} {o1 + off} ({R2 * math.cos(am):.10f} {R2 * math.sin(am):.10f} {z})')
        inner.append(f'({i0} {i1} {i1 + 8} {i0 + 8})'); outer.append(f'({o0} {o0 + 8} {o1 + 8} {o1})')
        fb.append(f'({i0} {i1} {o1} {o0})'); fb.append(f'({i0 + 8} {o0 + 8} {o1 + 8} {i1 + 8})')
    nl = '\n'
    return f'''scale 1;

nr {NR};    // cells across the gap
nt {NT};    // cells round each quarter

vertices
(
{nl.join('    ' + x for x in v)}
);

blocks
(
{nl.join(blocks)}
);

edges
(
{nl.join(edges)}
);

boundary
(
    inner        {{ type wall;  faces ( {' '.join(inner)} ); }}
    outer        {{ type wall;  faces ( {' '.join(outer)} ); }}
    frontAndBack {{ type empty; faces ( {' '.join(fb)} ); }}
);
'''


def fld(dims, init, inner, outer):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inner        {{ {inner} }}
    outer        {{ {outer} }}
    frontAndBack {{ type empty; }}
}}
'''


SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linear;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-12; relTol 0.01; }
    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-13; relTol 0.1; }
}

SIMPLE
{
    consistent        yes;
    nNonOrthogonalCorrectors 0;
    pRefCell          0;
    pRefValue         0;
    residualControl   { p 1e-9; U 1e-10; }
}

relaxationFactors { fields { p 1; } equations { U 0.9; } }
'''

CONTROL = '''application     simpleFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         20000;
deltaT          1;
writeControl    timeStep;
writeInterval   20000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{
    torque
    {
        type            forces;
        libs            (forces);
        writeControl    writeTime;
        patches         (inner);
        rho             rhoInf;
        rhoInf          1;
        CofR            (0 0 0);
    }
}
'''

ALLRUN = '''#!/bin/sh
# L4-P04 laminar circular Couette flow, OpenFOAM ESI: simpleFoam on a 2D annulus.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
simpleFoam > log.solver 2>&1
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
grep "converged in" log.solver
# torque on the inner cylinder (per 0.1 m depth): postProcessing/torque/0/moment.dat, z-component
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + bm() + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); omega 1;', 'type noSlip;') + END)
    write(f'{d}/0/p', h('volScalarField', '0', 'p') + fld('[0 2 -2 0 0 0 0]', '0', 'type zeroGradient;', 'type zeroGradient;') + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + f'transportModel  Newtonian;\n\nnu              {NU:g};\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L4-P04 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
