#!/usr/bin/env python3
"""Write the L4-P01 OpenFOAM case: laminar flow past a cylinder in a channel at Re = 100 (DFG benchmark 2D-2), pimpleFoam (ESI).

Geometry and data as defined on the FEATFLOW benchmark page: channel [0, 2.2] x [0, 0.41] m, cylinder centre (0.2, 0.2),
radius 0.05; nu = 0.001, rho = 1; parabolic inflow with maximum 1.5 m/s (mean 1.0); no-slip walls; outflow at x = 2.2.
Mesh: 12 blocks. The square [0.1, 0.3]^2 around the cylinder is an O-grid of four blocks; eight rectangles surround it.
Mesh factor N scales every count (N = 1: about 7 000 cells). Usage (repository root): python tools/make_l4p01_cases.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L4-P01/openfoam-esi/cylinder')
TITLE = 'Cylinder in a channel, Re = 100 (DFG 2D-2) - CFD Learning (MWI), L4-P01'
XC, YC, R = 0.2, 0.2, 0.05
XS, YS = (0.0, 0.1, 0.3, 2.2), (0.0, 0.1, 0.3, 0.41)
DZ = 0.01


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def bm():
    v = []
    idx = {}
    for z in (0, DZ):
        for j, y in enumerate(YS):
            for i, x in enumerate(XS):
                idx[(i, j, z)] = len(v); v.append(f'({x:g} {y:g} {z:g})')
        c = math.cos(math.pi / 4) * R
        for k, (dx, dy) in enumerate(((-c, -c), (c, -c), (c, c), (-c, c))):     # circle points SW, SE, NE, NW
            idx[('c', k, z)] = len(v); v.append(f'({XC + dx:.10f} {YC + dy:.10f} {z:g})')
    P = lambda i, j, z=0: idx[(i, j, z)]
    Cp = lambda k, z=0: idx[('c', k, z)]

    def hexa(a, b, c, d):   # a-b-c-d counter-clockwise in the z = 0 plane (as vertex keys)
        lo = [x if isinstance(x, int) else x for x in (a, b, c, d)]
        return lo
    blocks = []
    def add(q, cells, grading='simpleGrading (1 1 1)'):
        lo = [k for k in q]; hi = [k + (len(v) // 2) for k in q]
        blocks.append(f"    hex ({' '.join(map(str, lo + hi))}) ({cells}) {grading}")
    # outer rectangles (i, j = lower-left grid index), skipping the centre (1, 1)
    na, nb, nc, nt, nd = '$na', '$nb', '$nc', '$nt', '$nd'
    cnt_x = {0: na, 1: nt, 2: nd}; cnt_y = {0: nb, 1: nt, 2: nc}
    gx = {0: 1, 1: 1, 2: 8}
    for j in range(3):
        for i in range(3):
            if (i, j) == (1, 1): continue
            add([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], f'{cnt_x[i]} {cnt_y[j]} 1', f'simpleGrading ({gx[i]} 1 1)')
    # O-grid: box corners SW=(1,1), SE=(2,1), NE=(2,2), NW=(1,2); radial direction from circle (first index) to box
    box = [P(1, 1), P(2, 1), P(2, 2), P(1, 2)]
    # bottom: circle SW -> SE along the bottom box edge; local x = tangential, y = radial (from box to circle) -> grade towards circle
    add([box[0], box[1], Cp(1), Cp(0)], f'{nt} $nr 1', 'simpleGrading (1 $gr 1)')   # bottom block
    add([box[1], box[2], Cp(2), Cp(1)], f'{nt} $nr 1', 'simpleGrading (1 $gr 1)')   # right block
    add([box[2], box[3], Cp(3), Cp(2)], f'{nt} $nr 1', 'simpleGrading (1 $gr 1)')   # top block
    add([box[3], box[0], Cp(0), Cp(3)], f'{nt} $nr 1', 'simpleGrading (1 $gr 1)')   # left block
    half = len(v) // 2
    edges = []
    for k in range(4):
        a = -3 * math.pi / 4 + k * math.pi / 2 + math.pi / 4      # midpoint angles: -90 (S), 0 (E), 90 (N), 180 (W)
        for off, z in ((0, 0), (half, DZ)):
            edges.append(f'    arc {Cp(k) + off} {Cp((k + 1) % 4) + off} ({XC + R * math.cos(a):.10f} {YC + R * math.sin(a):.10f} {z:g})')
    def faces(quads):
        return ' '.join(f'({a} {b} {b + half} {a + half})' for a, b in quads)
    inlet = faces([(P(0, j + 1), P(0, j)) for j in range(3)])
    outlet = faces([(P(3, j), P(3, j + 1)) for j in range(3)])
    walls = faces([(P(i, 0), P(i + 1, 0)) for i in range(3)] + [(P(i + 1, 3), P(i, 3)) for i in range(3)])
    cyl = faces([(Cp((k + 1) % 4), Cp(k)) for k in range(4)])
    nl = '\n'
    return f'''scale 1;

// mesh factor N: na = 8N, nb = 8N, nc = 9N, nt = 16N (per quarter of the cylinder), nr = 16N, nd = 80N
na 8;
nb 8;
nc 9;
nt 16;
nr 16;
nd 80;
gr 0.2;     // radial grading of the O-grid: cells at the cylinder 5 times thinner than at the box edge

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
    inlet        {{ type patch; faces ( {inlet} ); }}
    outlet       {{ type patch; faces ( {outlet} ); }}
    walls        {{ type wall;  faces ( {walls} ); }}
    cylinder     {{ type wall;  faces ( {cyl} ); }}
    frontAndBack {{ type empty; faces ( ); }}
);

defaultPatch {{ name frontAndBack; type empty; }}
'''


def fld(dims, init, inlet, outlet, wall):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inlet        {{ {inlet} }}
    outlet       {{ {outlet} }}
    walls        {{ {wall} }}
    cylinder     {{ {wall} }}
    frontAndBack {{ type empty; }}
}}
'''


SETB = '''inletProfile
{
    field   U;

    expressions
    (
        {
            patch      inlet;
            target     value;
            expression #{ vector(4*1.5*pos().y()*(0.41 - pos().y())/sqr(0.41), 0, 0) #};   // maximum 1.5, mean 1.0
        }
    );
}
'''

SCHEMES = '''ddtSchemes      { default backward; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      Gauss linear;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    p      { solver GAMG; smoother DIC; tolerance 1e-8; relTol 0.01; }
    pFinal { $p; relTol 0; }
    "(U|UFinal)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0; }
}

PIMPLE
{
    momentumPredictor yes;
    nOuterCorrectors 1;
    nCorrectors      2;
    nNonOrthogonalCorrectors 1;
}
'''

CONTROL = '''application     pimpleFoam;

startFrom       latestTime;     // restarts from the last written time if the run is interrupted
startTime       0;
stopAt          endTime;
endTime         10;
deltaT          1e-4;
adjustTimeStep  yes;
maxCo           0.5;
writeControl    adjustable;
writeInterval   1;
purgeWrite      2;
writeFormat     binary;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   8;
runTimeModifiable true;

functions
{
    coeffs
    {
        type            forceCoeffs;
        libs            (forces);
        writeControl    timeStep;
        writeInterval   1;
        patches         (cylinder);
        rho             rhoInf;
        rhoInf          1;
        CofR            (0.2 0.2 0);
        liftDir         (0 1 0);
        dragDir         (1 0 0);
        pitchAxis       (0 0 1);
        magUInf         1;          // mean inflow velocity
        lRef            0.1;        // diameter
        Aref            0.001;      // diameter x depth (0.1 x 0.01)
    }
    probes
    {
        type            probes;
        libs            (sampling);
        writeControl    timeStep;
        writeInterval   1;
        fields          (p);
        probeLocations  ( (0.15 0.2 0.005) (0.25 0.2 0.005) );   // front and rear stagnation points (benchmark p_diff)
    }
}
'''

ALLRUN = '''#!/bin/sh
# L4-P01 cylinder in a channel, Re = 100 (DFG 2D-2), OpenFOAM ESI: pimpleFoam to t = 10 s.
cd "${0%/*}" || exit 1
if [ ! -d constant/polyMesh ]; then
    blockMesh > log.blockMesh 2>&1
    checkMesh > log.checkMesh 2>&1
    setExprBoundaryFields > log.setExprBoundaryFields 2>&1
fi
pimpleFoam >> log.solver 2>&1
touch case.foam
echo "Cd, Cl history: postProcessing/coeffs/0/coefficient.dat"
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + bm() + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type fixedValue; value uniform (0 0 0);', 'type zeroGradient;', 'type noSlip;') + END)
    write(f'{d}/0/p', h('volScalarField', '0', 'p') + fld('[0 2 -2 0 0 0 0]', '0', 'type zeroGradient;', 'type fixedValue; value uniform 0;', 'type zeroGradient;') + END)
    write(f'{d}/system/setExprBoundaryFieldsDict', h('dictionary', 'system', 'setExprBoundaryFieldsDict') + SETB + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + 'transportModel  Newtonian;\n\nnu              0.001;\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* 0.[0-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L4-P01 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
