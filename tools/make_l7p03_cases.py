#!/usr/bin/env python3
"""Write the L7-P03 OpenFOAM cases (ESI and Foundation): a cylinder oscillating in fluid at rest, Re = 100, KC = 5.
Cylinder D = 0.1 m inside a fixed outer circle R_b = 1.5 m (15 D; no-slip). Fluid rho = 1, nu = 1e-3.
Cylinder centre x_c(t) = -A sin(2 pi f t), A = KC D / (2 pi) = 0.0796 m, f = 2 Hz (U0 = A omega = 1 m/s): Re = U0 D/nu = 100,
KC = U0 / (f D) = 5, beta = Re/KC = 20. The mesh follows the cylinder by Laplacian smoothing with quadratic inverse-distance
diffusivity; the far field is 14 D away, so smoothing copes with a 0.8 D amplitude (Fluent's route on the page is remeshing).
Reference (opened 2026-12-11): Fourier-averaged added-mass and drag coefficients at KC = 5, beta = 20 from four 2D/3D
simulations, C_m 1.40-1.47, C_d 2.02-2.10 (arXiv 2103.06210, Table 3).
Usage (repository root): python3 tools/make_l7p03_cases.py   (variants by tools/run_l7p03.sh)
"""
import math, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R, RB, DZ, KC, F, NU = 0.05, 1.5, 0.01, 5.0, 2.0, 1e-3
A = KC * 2 * R / (2 * math.pi)
END = '\n// ************************************************************************* //\n'


def head(fl, cls, loc, obj):
    v = '    version     2.0;\n' if fl == 'esi' else ''
    return f'''/*--------------------------------*- C++ -*----------------------------------*\\
  Cylinder oscillating in fluid at rest, Re = 100, KC = 5 - CFD Learning (MWI), L7-P03  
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

nt 64;      // cells per quarter round; tools/run_l7p03.sh multiplies by N
nr 80;      // cells from the cylinder to the far wall
gr 47;      // radial grading: first cell 0.0015 m (Stokes layer 0.0126 m), growth 5 % per cell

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
    if fl == 'esi':
        return 'dynamicFvMesh   dynamicMotionSolverFvMesh;\nmotionSolverLibs (fvMotionSolvers);\nmotionSolver    displacementLaplacian;\ndisplacementLaplacianCoeffs\n{\n    diffusivity  quadratic inverseDistance (cylinder);   // stiff near the cylinder: the cells there move almost rigidly\n}\n'
    return 'mover\n{\n    type            motionSolver;\n    libs            ("libfvMotionSolvers.so");\n    motionSolver    displacementLaplacian;\n    diffusivity     quadratic inverseDistance (cylinder);\n}\n'


def main():
    for fl in ('esi', 'foundation'):
        D = os.path.join(ROOT, f'cases/L7-P03/openfoam-{fl}/oscillatingCylinder')
        if os.path.isdir(D): shutil.rmtree(D)
        w = lambda rel, cls, txt: (os.makedirs(os.path.dirname(os.path.join(D, rel)), exist_ok=True), open(os.path.join(D, rel), 'w').write(head(fl, cls, rel.split('/')[0], rel.split('/')[-1]) + txt + END))
        w('system/blockMeshDict', 'dictionary', block_mesh().replace('{scale}', 'scale' if fl == 'esi' else 'convertToMeters'))
        w('constant/dynamicMeshDict', 'dictionary', motion(fl))
        if fl == 'esi':
            w('constant/transportProperties', 'dictionary', 'transportModel  Newtonian;\nnu              0.001;\n')
            w('constant/turbulenceProperties', 'dictionary', 'simulationType  laminar;\n')
        else:
            w('constant/physicalProperties', 'dictionary', 'viscosityModel  constant;\nnu              [0 2 -1 0 0 0 0] 0.001;\n')
            w('constant/momentumTransport', 'dictionary', 'simulationType  laminar;\n')
        w('0/U', 'volVectorField', '''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{
    cylinder     { type movingWallVelocity; value uniform (0 0 0); }
    outer        { type noSlip; }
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
        cm = (f'        uniformValue    {{ type sine; frequency {F:g}; scale ({-A:.10f} 0 0); level (0 0 0); }}\n' if fl == 'esi' else f'        uniformValue    sine;\n        uniformValueCoeffs {{ amplitude ({-A:.10f} 0 0); frequency {F:g}; start 0; level (0 0 0); }}\n')
        w('0/pointDisplacement', 'pointVectorField', '''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{
    cylinder
    {
        type            uniformFixedValue;   // x_c = -A sin(2 pi f t)
CYLMOTION    }
    outer        { type fixedValue; value uniform (0 0 0); }
    frontAndBack { type empty; }
}
'''.replace('CYLMOTION', cm))
        app = 'application     pimpleFoam;' if fl == 'esi' else 'solver          incompressibleFluid;'
        lib = '(sampling)' if fl == 'esi' else '("libsampling.so")'
        w('system/controlDict', 'dictionary', f'''{app}
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         3;              // six periods of 0.5 s; coefficients from the last four
deltaT          0.0005;         // 1000 steps per period; tools/run_l7p03.sh varies it
writeControl    {'adjustable' if fl == 'esi' else 'adjustableRunTime'};
writeInterval   0.5;
writeFormat     ascii;
writePrecision  12;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  no;

functions
{{
    forces
    {{
        type            forces;
        libs            {'(forces)' if fl == 'esi' else '("libforces.so")'};
        writeControl    timeStep;
        writeInterval   1;
        patches         (cylinder);
        rho             rhoInf;
        rhoInf          1;
        CofR            (0 0 0);
    }}
}}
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
{cmp}    nOuterCorrectors    2;
    nCorrectors         2;
    nNonOrthogonalCorrectors 1;
    pRefPoint           (0 1.4 0.005);
    pRefValue           0;
}}
''')
        run = 'pimpleFoam' if fl == 'esi' else 'foamRun'
        open(os.path.join(D, 'Allrun'), 'w').write(f'#!/bin/sh\n# L7-P03 cylinder oscillating in fluid at rest (Re = 100, KC = 5), OpenFOAM {"ESI" if fl == "esi" else "Foundation (v13/v14)"}: blockMesh, {run}.\ncd "${{0%/*}}" || exit 1\nblockMesh > log.blockMesh 2>&1\ncheckMesh > log.checkMesh 2>&1\n{run} > log.solver 2>&1\ntouch case.foam\n# force on the cylinder: postProcessing/forces/0/ (tools/l7p03_summary.py reads it)\n')
        open(os.path.join(D, 'Allclean'), 'w').write('#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0.* [1-9]* constant/polyMesh postProcessing log.* case.foam\n')
        print('wrote', D)
    print(f'A = {A:.6f} m, f = {F} Hz, U0 = {A*2*math.pi*F:.4f} m/s, Re = {A*2*math.pi*F*2*R/NU:.1f}')


if __name__ == '__main__':
    main()
