#!/usr/bin/env python3
"""Write the L4-P05 OpenFOAM case: sliding mesh (AMI) test in laminar circular Couette flow.
Same flow as L4-P04 (R1 = 0.5 m, R2 = 1 m, inner wall Omega = 1 rad/s, outer wall at rest, nu = 0.05 m2/s, Re = 5), but the
mesh is split at Ri = 0.75 m into an inner ring that rotates with the inner wall (solid-body mesh motion) and a fixed outer
ring. The rings meet at a cyclicAMI sliding interface with different cell counts round (24 and 30 per quarter, non-conformal).
pimpleFoam (transient, moving mesh) from rest to t = 10 s: the exact steady solution u_theta = A r + B/r is unchanged by
the mesh motion, so every deviation is a numerical error of the sliding-mesh method.
Mesh factor N multiplies all counts (tools/run_l4p05.sh). Usage (repository root): python tools/make_l4p05_cases.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L4-P05/openfoam-esi/slidingCouette')
R1, RI, R2, NU = 0.5, 0.75, 1.0, 0.05
TITLE = 'Sliding mesh (AMI) in circular Couette flow - CFD Learning (MWI), L4-P05'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def ring(ra, rb, v0, ntv, nrv, zone):
    """Four 90-degree blocks between radii ra and rb; vertices numbered from v0. Returns vertices, blocks, edges, faces."""
    v = []
    for z in (0, 0.1):
        for k in range(4):
            a = k * math.pi / 2
            v.append(f'({ra * math.cos(a):.10f} {ra * math.sin(a):.10f} {z})')
            v.append(f'({rb * math.cos(a):.10f} {rb * math.sin(a):.10f} {z})')
    blocks, edges, fin, fout, fb = [], [], [], [], []
    for k in range(4):
        k2 = (k + 1) % 4
        i0, o0, i1, o1 = v0 + 2 * k, v0 + 2 * k + 1, v0 + 2 * k2, v0 + 2 * k2 + 1
        blocks.append(f'    hex ({i0} {o0} {o1} {i1} {i0 + 8} {o0 + 8} {o1 + 8} {i1 + 8}) {zone} (${nrv} ${ntv} 1) simpleGrading (1 1 1)')
        am = k * math.pi / 2 + math.pi / 4
        for z, off in ((0, 0), (0.1, 8)):
            edges.append(f'    arc {i0 + off} {i1 + off} ({ra * math.cos(am):.10f} {ra * math.sin(am):.10f} {z})')
            edges.append(f'    arc {o0 + off} {o1 + off} ({rb * math.cos(am):.10f} {rb * math.sin(am):.10f} {z})')
        fin.append(f'({i0} {i1} {i1 + 8} {i0 + 8})'); fout.append(f'({o0} {o0 + 8} {o1 + 8} {o1})')
        fb.append(f'({i0} {i1} {o1} {o0})'); fb.append(f'({i0 + 8} {o0 + 8} {o1 + 8} {i1 + 8})')
    return v, blocks, edges, fin, fout, fb


def bm():
    v1, b1, e1, in1, out1, fb1 = ring(R1, RI, 0, 'nt1', 'nr1', 'rotor')
    v2, b2, e2, in2, out2, fb2 = ring(RI, R2, 16, 'nt2', 'nr2', 'stator')
    nl = '\n'
    return f'''scale 1;

// mesh factor N = 1 (tools/run_l4p05.sh multiplies every count by N)
nr1 10;     // cells across the rotating inner ring (R1 to Ri)
nr2 10;     // cells across the fixed outer ring (Ri to R2)
nt1 24;     // cells round each quarter, inner ring
nt2 30;     // cells round each quarter, outer ring: the sliding interface is non-conformal

vertices
(
{nl.join('    ' + x for x in v1 + v2)}
);

blocks
(
{nl.join(b1 + b2)}
);

edges
(
{nl.join(e1 + e2)}
);

boundary
(
    inner        {{ type wall;  faces ( {' '.join(in1)} ); }}
    outer        {{ type wall;  faces ( {' '.join(out2)} ); }}
    AMI1         {{ type cyclicAMI; neighbourPatch AMI2; transform noOrdering; faces ( {' '.join(out1)} ); }}
    AMI2         {{ type cyclicAMI; neighbourPatch AMI1; transform noOrdering; faces ( {' '.join(in2)} ); }}
    frontAndBack {{ type empty; faces ( {' '.join(fb1 + fb2)} ); }}
);
'''


def fld(dims, init, inner, outer):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inner        {{ {inner} }}
    outer        {{ {outer} }}
    "AMI.*"      {{ type cyclicAMI; value $internalField; }}
    frontAndBack {{ type empty; }}
}}
'''


DYN = '''dynamicFvMesh   dynamicMotionSolverFvMesh;

motionSolver    solidBody;

cellZone        rotor;

solidBodyMotionFunction  rotatingMotion;

origin          (0 0 0);
axis            (0 0 1);
omega           1;          // rad/s, the same as the inner wall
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
    "pcorr.*"   { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }
    p           { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.01; }
    pFinal      { $p; relTol 0; }
    "U.*"       { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0; }
}

PIMPLE
{
    correctPhi          yes;
    nOuterCorrectors    2;
    nCorrectors         2;
    nNonOrthogonalCorrectors 1;
    pRefPoint           (0 0.9 0.05);
    pRefValue           0;
}
'''

CONTROL = '''application     pimpleFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         10;             // diffusion time (R2 - R1)^2 / nu = 5 s; the slowest transient decays by e^-20 by t = 10 s
deltaT          0.01;           // the rotor moves 0.5 degree per step; tools/run_l4p05.sh sets 0.01 / N
writeControl    adjustable;
writeInterval   2;
purgeWrite      0;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  no;

functions
{
    torque
    {
        type            forces;
        libs            (forces);
        writeControl    timeStep;
        writeInterval   10;
        patches         (inner);
        rho             rhoInf;
        rhoInf          1;
        CofR            (0 0 0);
    }
}
'''

ALLRUN = '''#!/bin/sh
# L4-P05 sliding mesh in circular Couette flow, OpenFOAM ESI: blockMesh (two rings, cellZone rotor), pimpleFoam with mesh motion.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
pimpleFoam > log.solver 2>&1
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
# torque on the inner cylinder (per 0.1 m depth): postProcessing/torque/0/moment.dat, z-component
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + bm() + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type movingWallVelocity; value uniform (0 0 0);', 'type noSlip;') + END)
    write(f'{d}/0/p', h('volScalarField', '0', 'p') + fld('[0 2 -2 0 0 0 0]', '0', 'type zeroGradient;', 'type zeroGradient;') + END)
    write(f'{d}/constant/dynamicMeshDict', h('dictionary', 'constant', 'dynamicMeshDict') + DYN + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + f'transportModel  Newtonian;\n\nnu              {NU:g};\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* 0.[0-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L4-P05 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
