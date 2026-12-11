#!/usr/bin/env python3
"""Write the L7-P08 OpenFOAM cases (ESI and Foundation): a cylinder on a spring inside a fixed outer cylinder (six DOF).
Cylinder R = 0.05 m, outer wall Rb = 0.2 m (slip); fluid rho = 1, nu = 1e-7 (practically inviscid: the cylinder wall is a moving no-slip wall but its shear is negligible). Depth 0.01 m.
Cylinder mass = displaced fluid mass (density ratio 1): m = rho pi R^2 d. It moves along y only (sixDoFRigidBodyMotion,
line + orientation constraints), on a linear spring whose anchor is 0.0025 m (R/20) below the start: it is released from
rest 0.0025 m above equilibrium.
Exact (small-amplitude potential flow, concentric added mass): m_a = rho pi R^2 d (Rb^2 + R^2)/(Rb^2 - R^2);
period T = 2 pi sqrt((m + m_a)/k). k is chosen so that T = 1 s; without the fluid the period would be 0.6847 s.
Usage (repository root): python3 tools/make_l7p08_cases.py   (variants by tools/run_l7p08.sh)
"""
import math, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R, RB, DZ, A0 = 0.05, 0.2, 0.01, 0.0025
M = math.pi * R ** 2 * DZ
MA = M * (RB ** 2 + R ** 2) / (RB ** 2 - R ** 2)
K = 4 * math.pi ** 2 * (M + MA)
END = '\n// ************************************************************************* //\n'


def head(fl, cls, loc, obj):
    v = '    version     2.0;\n' if fl == 'esi' else ''
    return f'''/*--------------------------------*- C++ -*----------------------------------*\\
  Cylinder on a spring in a fixed outer cylinder (six DOF) - CFD Learning (MWI), L7-P08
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


def block_mesh():
    v = []
    for z in (0, DZ):
        for r in (R, RB):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                v.append(f'    ({r*math.cos(a):.10f} {r*math.sin(a):.10f} {z})')
    # index: z*8 + ring*4 + k
    idx = lambda z, ring, k: z * 8 + ring * 4 + (k % 4)
    blocks, edges = [], []
    for k in range(4):
        blocks.append(f'    hex ({idx(0,0,k)} {idx(0,1,k)} {idx(0,1,k+1)} {idx(0,0,k+1)} {idx(1,0,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(1,0,k+1)}) ($nr $nt 1) simpleGrading ($gr 1 1)')
        for z in (0, 1):
            for ring, r in ((0, R), (1, RB)):
                a = math.pi / 2 + k * math.pi / 2
                zz = 0 if z == 0 else DZ
                edges.append(f'    arc {idx(z,ring,k)} {idx(z,ring,k+1)} ({r*math.cos(a):.10f} {r*math.sin(a):.10f} {zz})')
    inner = ' '.join(f'({idx(0,0,k)} {idx(0,0,k+1)} {idx(1,0,k+1)} {idx(1,0,k)})' for k in range(4))
    outer = ' '.join(f'({idx(0,1,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(0,1,k+1)})' for k in range(4))
    fb = ' '.join(f'({idx(0,0,k)} {idx(0,0,k+1)} {idx(0,1,k+1)} {idx(0,1,k)}) ({idx(1,0,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(1,0,k+1)})' for k in range(4))
    return f'''{{scale}} 1;

nt 32;      // cells per quarter round; tools/run_l7p08.sh multiplies by N
nr 30;      // cells across the gap
gr 4;       // radial grading: outer cells 4 times thicker than at the cylinder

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
    cylinder     {{ type wall;  faces ( {inner} ); }}
    outer        {{ type wall;  faces ( {outer} ); }}
    frontAndBack {{ type empty; faces ( {fb} ); }}
);
'''


def motion(fl):
    body = f'''    patches         (cylinder);
    innerDistance   0.02;           // cells within 0.02 m of the cylinder move with it
    outerDistance   0.13;           // cells beyond 0.13 m stay fixed; in between the motion is blended
    mass            {M:.10g};       // = displaced fluid mass (density ratio 1)
    centreOfMass    (0 0 {DZ/2});
    momentOfInertia (1e-6 1e-6 1e-6);   // rotation is constrained
    g               (0 0 0);
    rho             rhoInf;
    rhoInf          1;
    report          on;
    accelerationRelaxation 0.4;     // needed: the added mass (1.13 m) exceeds the body mass; tools/run_l7p08.sh varies it
    solver          {{ type Newmark; }}
    constraints
    {{
        yLine       {{ sixDoFRigidBodyMotionConstraint line; centreOfRotation (0 0 {DZ/2}); direction (0 1 0); }}
        noRotation  {{ sixDoFRigidBodyMotionConstraint orientation; centreOfRotation (0 0 {DZ/2}); }}
    }}
    restraints
    {{
        spring
        {{
            sixDoFRigidBodyMotionRestraint linearSpring;
            anchor          (0 {-A0} {DZ/2});     // equilibrium 0.0025 m below the start
            refAttachmentPt (0 0 {DZ/2});
            stiffness       {K:.10g};       // N/m, gives T = 1 s with the exact added mass
            damping         0;
            restLength      0;
        }}
    }}
'''
    if fl == 'esi':
        return 'dynamicFvMesh   dynamicMotionSolverFvMesh;\nmotionSolverLibs (sixDoFRigidBodyMotion);\nmotionSolver    sixDoFRigidBodyMotion;\n\n' + body
    return 'mover\n{\n    type            motionSolver;\n    libs            ("libsixDoFRigidBodyMotion.so");\n    motionSolver    sixDoFRigidBodyMotion;\n\n' + body.replace('\n    ', '\n        ').replace('    patches', '        patches', 1) + '}\n'


def main():
    for fl in ('esi', 'foundation'):
        D = os.path.join(ROOT, f'cases/L7-P08/openfoam-{fl}/springCylinder')
        if os.path.isdir(D): shutil.rmtree(D)
        w = lambda rel, cls, txt: (os.makedirs(os.path.dirname(os.path.join(D, rel)), exist_ok=True), open(os.path.join(D, rel), 'w').write(head(fl, cls, rel.split('/')[0], rel.split('/')[-1]) + txt + END))
        w('system/blockMeshDict', 'dictionary', block_mesh().replace('{scale}', 'scale' if fl == 'esi' else 'convertToMeters'))
        w('constant/dynamicMeshDict', 'dictionary', motion(fl))
        if fl == 'esi':
            w('constant/transportProperties', 'dictionary', 'transportModel  Newtonian;\nnu              1e-07;\n')
            w('constant/turbulenceProperties', 'dictionary', 'simulationType  laminar;\n')
        else:
            w('constant/physicalProperties', 'dictionary', 'viscosityModel  constant;\nnu              [0 2 -1 0 0 0 0] 1e-07;\n')
            w('constant/momentumTransport', 'dictionary', 'simulationType  laminar;\n')
        w('0/U', 'volVectorField', '''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{
    cylinder     { type movingWallVelocity; value uniform (0 0 0); }   // no slip, but with nu = 1e-7 the wall shear is negligible: the flow stays nearly potential
    outer        { type slip; }
    frontAndBack { type empty; }
}
''')
        w('0/p', 'volScalarField', '''dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0;
boundaryField
{
    cylinder     { type zeroGradient; }
    outer        { type zeroGradient; }
    frontAndBack { type empty; }
}
''')
        w('0/pointDisplacement', 'pointVectorField', '''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{
    cylinder     { type calculated; value uniform (0 0 0); }
    outer        { type fixedValue; value uniform (0 0 0); }
    frontAndBack { type empty; }
}
''')
        app = 'application     pimpleFoam;' if fl == 'esi' else 'solver          incompressibleFluid;'
        lib = '(sampling)' if fl == 'esi' else '("libsampling.so")'
        w('system/controlDict', 'dictionary', f'''{app}
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         3;              // three periods
deltaT          0.005;          // 200 steps per period; tools/run_l7p08.sh varies it
writeControl    {'adjustable' if fl == 'esi' else 'adjustableRunTime'};
writeInterval   0.5;
writeFormat     ascii;
writePrecision  12;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  no;
''')
        w('system/fvSchemes', 'dictionary', '''ddtSchemes      { default backward; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,U) Gauss linear; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes   { default corrected; }
''')
        cmp = '    correctMeshPhi      yes;\n' if fl == 'foundation' else ''
        w('system/fvSolution', 'dictionary', f'''solvers
{{
    "pcorr.*"   {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }}
    p           {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.01; }}
    pFinal      {{ $p; relTol 0; }}
    "U.*"       {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0; }}
    "cellDisplacement.*" {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }}
}}
PIMPLE
{{
    correctPhi          yes;
{cmp}    moveMeshOuterCorrectors yes;   // the body moves inside every outer corrector (strong coupling)
    nOuterCorrectors    10;
    nCorrectors         2;
    nNonOrthogonalCorrectors 1;
    pRefPoint           (0 0.19 0.005);
    pRefValue           0;
}}
''')
        run = 'pimpleFoam' if fl == 'esi' else 'foamRun'
        open(os.path.join(D, 'Allrun'), 'w').write(f'#!/bin/sh\n# L7-P08 cylinder on a spring (six DOF), OpenFOAM {"ESI" if fl == "esi" else "Foundation (v13/v14)"}: blockMesh, {run}.\ncd "${{0%/*}}" || exit 1\nblockMesh > log.blockMesh 2>&1\ncheckMesh > log.checkMesh 2>&1\n{run} > log.solver 2>&1\ntouch case.foam\n# centre of mass against time: lines "Centre of mass" in log.solver (tools/l7p08_exact.py reads them)\n')
        open(os.path.join(D, 'Allclean'), 'w').write('#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0.* [1-9]* constant/polyMesh postProcessing log.* case.foam\n')
        print('wrote', D)
    print(f'm = {M:.6g} kg, m_a = {MA:.6g} kg, k = {K:.6g} N/m, T = 1 s, T_vacuum = {2*math.pi*math.sqrt(M/K):.5f} s')


if __name__ == '__main__':
    main()
