#!/usr/bin/env python3
"""Write the L7-P12 OpenFOAM cases (ESI and Foundation): Stokes flow in an eccentric journal bearing, inner cylinder rotating.
Inner cylinder r1 = 0.02 m centred at (0, -0.01); fixed outer cylinder r2 = 0.04 m centred at the origin (eccentricity
e = 0.01 m, half the mean gap). Omega = 1 rad/s counter-clockwise, nu = 0.01 m^2/s, rho = 1: Re = Omega r1 (r2 - r1)/nu = 0.04.
A rotor ring r1 < r < rm = 0.026 m (centred on the inner cylinder) is the cell zone for MRF and the rotating part for sliding.
Four ways to make the inner cylinder turn, all with the same exact answer (Wannier 1950; tools/wannier_exact.py):
  wall     - static mesh, rotatingWallVelocity on the cylinder (steady)
  mrf      - static mesh, MRF zone 'rotor' (steady)
  sliding  - rotor ring turns with the cylinder (solidBody rotatingMotion), interface at rm (ESI cyclicAMI, Foundation NCC), transient
Usage (repository root): python3 tools/make_l7p12_cases.py   (variants by tools/run_l7p12.sh)
"""
import math, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R1, R2, E, RM, DZ, OM, NU = 0.02, 0.04, 0.01, 0.026, 0.01, 1.0, 0.01
END = '\n// ************************************************************************* //\n'

def head(fl, cls, loc, obj):
    v = '    version     2.0;\n' if fl == 'esi' else ''
    return f'''/*--------------------------------*- C++ -*----------------------------------*\\
  Eccentric journal bearing, inner cylinder rotating (Stokes flow) - CFD Learning (MWI), L7-P12
\\*---------------------------------------------------------------------------*/
FoamFile
{{
{v}    format      ascii;
    class       {cls};
    location    "{loc}";
    object      {obj};
}}
// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

'''

def on_ring(ring, a):
    """Point of a ring on the ray from the inner cylinder's centre at angle a (keeps the radial grid lines straight from
    that centre, which keeps the cells near the outer wall close to orthogonal)."""
    (cx, cy), r = ring
    if (cx, cy) == (0, -E): return cx + r * math.cos(a), cy + r * math.sin(a)
    dx, dy = math.cos(a), math.sin(a); b = 0 * dx + (-E) * dy
    t = -b + math.sqrt(b * b - E * E + r * r)
    return 0 + t * dx, -E + t * dy

def block_mesh(split, scale_kw):
    rings = [((0, -E), R1), ((0, -E), RM), ((0, 0), R2)] + ([((0, -E), RM)] if split else [])
    v = []
    for z in (0, DZ):
        for (cx, cy), r in rings:
            for k in range(4):
                x, y = on_ring(((cx, cy), r), k * math.pi / 2)
                v.append(f'    ({x:.10f} {y:.10f} {z})')
    nr = len(rings)
    idx = lambda z, ring, k: z * 4 * nr + ring * 4 + (k % 4)
    s1 = 3 if split else 1      # stator's inner ring (duplicate of rm when split)
    blocks, edges = [], []
    for k in range(4):
        blocks.append(f'    hex ({idx(0,0,k)} {idx(0,1,k)} {idx(0,1,k+1)} {idx(0,0,k+1)} {idx(1,0,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(1,0,k+1)}) rotor ($nrr $nt 1) simpleGrading (1 1 1)')
        blocks.append(f'    hex ({idx(0,s1,k)} {idx(0,2,k)} {idx(0,2,k+1)} {idx(0,s1,k+1)} {idx(1,s1,k)} {idx(1,2,k)} {idx(1,2,k+1)} {idx(1,s1,k+1)}) stator ($nrs $nt 1) simpleGrading (1 1 1)')
    for z in (0, 1):
        for ring in range(nr):
            (cx, cy), r = rings[ring]
            for k in range(4):
                x, y = on_ring(rings[ring], math.pi / 4 + k * math.pi / 2)
                edges.append(f'    arc {idx(z,ring,k)} {idx(z,ring,k+1)} ({x:.10f} {y:.10f} {0 if z == 0 else DZ})')
    ring_faces = lambda ring, out: ' '.join((f'({idx(0,ring,k)} {idx(1,ring,k)} {idx(1,ring,k+1)} {idx(0,ring,k+1)})' if out else f'({idx(0,ring,k)} {idx(0,ring,k+1)} {idx(1,ring,k+1)} {idx(1,ring,k)})') for k in range(4))
    fb = []
    for k in range(4):
        for a, b in ((0, 1), (s1, 2)):
            fb.append(f'({idx(0,a,k)} {idx(0,a,k+1)} {idx(0,b,k+1)} {idx(0,b,k)}) ({idx(1,a,k)} {idx(1,b,k)} {idx(1,b,k+1)} {idx(1,a,k+1)})')
    ami = (f'    AMI1         {{ type cyclicAMI; neighbourPatch AMI2; transform noOrdering; faces ( {ring_faces(1, True)} ); }}\n'
           f'    AMI2         {{ type cyclicAMI; neighbourPatch AMI1; transform noOrdering; faces ( {ring_faces(3, False)} ); }}\n') if split else ''
    return f'''{scale_kw} 1;

nt  40;     // cells per quarter round; tools/run_l7p12.sh multiplies by N
nrr 8;      // rotor ring, r1 to rm
nrs 16;     // stator, rm to the outer cylinder (gap 0.004 to 0.024 m)

vertices
(
{chr(10).join(v)}
);

blocks
(
{chr(10).join(blocks)}
);

edges
(
{chr(10).join(edges)}
);

boundary
(
    inner        {{ type wall;  faces ( {ring_faces(0, False)} ); }}
    outer        {{ type wall;  faces ( {ring_faces(2, True)} ); }}
{ami}    frontAndBack {{ type empty; faces ( {' '.join(fb)} ); }}
);
'''

def main():
    for fl in ('esi', 'foundation'):
        base = os.path.join(ROOT, f'cases/L7-P12/openfoam-{fl}')
        if os.path.isdir(base): shutil.rmtree(base)
        for var in ('wall', 'mrf', 'sliding'):
            D = os.path.join(base, f'bearing-{var}')
            w = lambda rel, cls, txt: (os.makedirs(os.path.dirname(os.path.join(D, rel)), exist_ok=True), open(os.path.join(D, rel), 'w').write(head(fl, cls, rel.split('/')[0], rel.split('/')[-1]) + txt + END))
            split = (var == 'sliding' and fl == 'esi')
            w('system/blockMeshDict', 'dictionary', block_mesh(split, 'scale' if fl == 'esi' else 'convertToMeters'))
            if fl == 'esi':
                w('constant/transportProperties', 'dictionary', f'transportModel  Newtonian;\nnu              {NU};\n')
                w('constant/turbulenceProperties', 'dictionary', 'simulationType  laminar;\n')
            else:
                w('constant/physicalProperties', 'dictionary', f'viscosityModel  constant;\nnu              [0 2 -1 0 0 0 0] {NU};\n')
                w('constant/momentumTransport', 'dictionary', 'simulationType  laminar;\n')
            if var == 'mrf':
                w('constant/MRFProperties', 'dictionary', (f'MRF1\n{{\n    cellZone    rotor;\n    active      yes;\n    nonRotatingPatches ();\n    origin      (0 {-E} 0);\n    axis        (0 0 1);\n    omega       {OM};\n}}\n') if fl == 'esi'
                  else f'MRF\n{{\n    cellZone    rotor;\n    origin      (0 {-E} 0);\n    axis        (0 0 1);\n    omega       {OM};\n}}\n')
            if var == 'sliding':
                body = f'    solidBodyMotionFunction rotatingMotion;\n    origin      (0 {-E} 0);\n    axis        (0 0 1);\n    omega       {OM};\n'
                if fl == 'esi':
                    w('constant/dynamicMeshDict', 'dictionary', f'dynamicFvMesh   dynamicMotionSolverFvMesh;\nmotionSolverLibs (fvMotionSolvers);\nmotionSolver    solidBody;\ncellZone        rotor;\n{body}')
                else:
                    w('constant/dynamicMeshDict', 'dictionary', f'mover\n{{\n    type            motionSolver;\n    libs            ("libfvMotionSolvers.so");\n    motionSolver    solidBody;\n    cellZone        rotor;\n{body}}}\n')
                    w('system/createBafflesDict', 'dictionary', f'''internalFacesOnly true;
baffles
{{
    nonCouple
    {{
        type        surface;
        surface     cylinder;
        point1      (0 {-E} -1);
        point2      (0 {-E} 1);
        radius      {RM};
        owner       {{ name nonCouple1; type patch; }}
        neighbour   {{ name nonCouple2; type patch; }}
    }}
}}
''')
            innerU = {'wall': f'type rotatingWallVelocity; origin (0 {-E} 0); axis (0 0 1); omega {OM}; value uniform (0 0 0);',
                      'mrf': 'type fixedValue; value uniform (0 0 0);' if fl == 'esi' else 'type MRFnoSlip;',
                      'sliding': 'type movingWallVelocity; value uniform (0 0 0);'}[var]
            extra = ''
            if split: extra = '    "AMI.*"      { type cyclicAMI; }\n'
            if var == 'sliding' and fl == 'foundation': extra = '    "nonCouple.*" { type zeroGradient; }\n    "nonConformalCyclic.*" { type nonConformalCyclic; }\n    "nonConformalError.*" { type nonConformalError; }\n'
            w('0/U', 'volVectorField', f'''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{{
    inner        {{ {innerU} }}   // MRF (ESI): a wall inside the MRF zone turns with it
    outer        {{ type noSlip; }}
    frontAndBack {{ type empty; }}
{extra}}}
''')
            w('0/p', 'volScalarField', f'''dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0;
boundaryField
{{
    inner        {{ type zeroGradient; }}
    outer        {{ type zeroGradient; }}
    frontAndBack {{ type empty; }}
{extra}}}
''')
            steady = var != 'sliding'
            app = ('application     simpleFoam;' if steady else 'application     pimpleFoam;') if fl == 'esi' else 'solver          incompressibleFluid;'
            lib = '(forces)' if fl == 'esi' else '("libforces.so")'
            ctrl = ('endTime         2000;\ndeltaT          1;\nwriteControl    timeStep;\nwriteInterval   2000;\n' if steady else
                    f'endTime         1.5;\ndeltaT          0.002;\nwriteControl    {"adjustable" if fl == "esi" else "adjustableRunTime"};\nwriteInterval   0.5;\n')
            w('system/controlDict', 'dictionary', f'''{app}
startFrom       startTime;
startTime       0;
stopAt          endTime;
{ctrl}writeFormat     ascii;
writePrecision  12;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{{
    forces
    {{
        type            forces;
        libs            {lib};
        writeControl    timeStep;
        writeInterval   1;
        patches         (inner);
        rho             rhoInf;
        rhoInf          1;
        CofR            (0 {-E} 0);   // torque about the cylinder's own axis
    }}
}}
''')
            ddt = 'steadyState' if steady else 'backward'
            w('system/fvSchemes', 'dictionary', f'''ddtSchemes      {{ default {ddt}; }}
gradSchemes     {{ default Gauss linear; }}
divSchemes      {{ default none; div(phi,U) {'bounded ' if steady else ''}Gauss linear; div((nuEff*dev2(T(grad(U))))) Gauss linear; }}
laplacianSchemes {{ default Gauss linear corrected; }}
interpolationSchemes {{ default linear; }}
snGradSchemes   {{ default corrected; }}
''')
            if steady:
                alg = '''SIMPLE
{
    consistent      yes;
    nNonOrthogonalCorrectors 1;
    pRefPoint       (0 0.035 0.005);
    pRefValue       0;
    residualControl { p 1e-8; U 1e-10; }
}
relaxationFactors { equations { U 0.9; ".*" 0.9; } fields { p 1; } }
'''
            else:
                alg = '''PIMPLE
{
    correctPhi          yes;
    momentumPredictor   no;      // with the momentum predictor this very viscous (Re = 0.04) transient blew up in two steps
''' + ('    correctMeshPhi      no;\n' if fl == 'foundation' else '') + '''    nOuterCorrectors    2;
    nCorrectors         2;
    nNonOrthogonalCorrectors 1;
    pRefPoint           (0 0.035 0.005);
    pRefValue           0;
}
'''
            w('system/fvSolution', 'dictionary', f'''solvers
{{
    "(p|pcorr).*" {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol {'0.01' if steady else '0'}; }}
    "U.*"       {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0; }}
}}
{alg}''')
            run = ('simpleFoam' if steady else 'pimpleFoam') if fl == 'esi' else 'foamRun'
            pre = 'createBaffles -overwrite > log.createBaffles 2>&1\nsplitBaffles -overwrite > log.splitBaffles 2>&1\ncreateNonConformalCouples -overwrite nonCouple1 nonCouple2 > log.createNCC 2>&1\n' if (var == 'sliding' and fl == 'foundation') else ''
            open(os.path.join(D, 'Allrun'), 'w').write(f'#!/bin/sh\n# L7-P12 eccentric journal bearing, variant {var}, OpenFOAM {"ESI" if fl == "esi" else "Foundation (v13/v14)"}.\ncd "${{0%/*}}" || exit 1\nblockMesh > log.blockMesh 2>&1\n{pre}checkMesh > log.checkMesh 2>&1\n{run} > log.solver 2>&1\ntouch case.foam\n# torque about the cylinder axis: postProcessing/forces/0/moment.dat (ESI) or forces.dat (Foundation), z component\n')
            print('wrote', D)
    import importlib.util, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from wannier_exact import inner_torque
    T = NU * inner_torque(R1, R2, E, OM * R1)
    print(f'exact torque on the inner cylinder: {T:.6e} N m per metre ({T*DZ:.6e} for the 0.01 m deep case)')

if __name__ == '__main__':
    main()
