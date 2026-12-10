#!/usr/bin/env python3
"""Write the L7-P01 OpenFOAM ESI case: a piston oscillating at the closed end of a slip-walled channel (deforming mesh).
x_p(t) = a sin(w t) with a = 0.25 m, w = 2 pi rad/s; outlet at x = L = 2 m (p = 0); channel height 0.5 m; slip walls.
Incompressible: the exact solution is plug flow u = a w cos(w t) everywhere and p(x) = -rho a w^2 sin(w t) (L - x).
The fluid cells stretch and squeeze with the piston (displacementLaplacian mesh smoothing); because the exact answer is
uniform, any non-uniform velocity is an error of the moving-mesh method (geometric conservation).
Diffusivity variants: uniform (cells stretch equally) and inverseDistance (cells near the piston move almost rigidly).
Usage (repository root): python tools/make_l7p01_cases.py    (mesh factor N and dt are set by tools/run_l7p01.sh)
"""
import math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L7-P01/openfoam-esi/pistonChannel')
A, W, L, H = 0.25, 2 * math.pi, 2.0, 0.5
END = '\n// ************************************************************************* //\n'


def head(cls, loc, obj):
    return f'''/*--------------------------------*- C++ -*----------------------------------*\\
  Piston in a slip channel, deforming mesh - CFD Learning (MWI), L7-P01
\\*---------------------------------------------------------------------------*/
FoamFile
{{
    version     2.0;
    format      ascii;
    class       {cls};
    location    "{loc}";
    object      {obj};
}}
// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

'''


FILES = {
'system/blockMeshDict': ('dictionary', 'system', f'''scale 1;

nx 40;      // tools/run_l7p01.sh multiplies by N
ny 10;

vertices ( (0 0 0) ({L} 0 0) ({L} {H} 0) (0 {H} 0) (0 0 0.1) ({L} 0 0.1) ({L} {H} 0.1) (0 {H} 0.1) );
blocks ( hex (0 1 2 3 4 5 6 7) ($nx $ny 1) simpleGrading (1 1 1) );
boundary
(
    piston      {{ type wall;  faces ( (0 4 7 3) ); }}
    outlet      {{ type patch; faces ( (1 2 6 5) ); }}
    walls       {{ type wall;  faces ( (0 1 5 4) (3 7 6 2) ); }}
    frontAndBack {{ type empty; faces ( (0 3 2 1) (4 5 6 7) ); }}
);
'''),
'constant/dynamicMeshDict': ('dictionary', 'constant', '''dynamicFvMesh   dynamicMotionSolverFvMesh;
motionSolverLibs (fvMotionSolvers);
motionSolver    displacementLaplacian;

displacementLaplacianCoeffs
{
    diffusivity  uniform;           // tools/run_l7p01.sh: "inverseDistance (piston)" for the second variant
}
'''),
'constant/transportProperties': ('dictionary', 'constant', 'transportModel  Newtonian;\nnu              0.01;\n'),
'constant/turbulenceProperties': ('dictionary', 'constant', 'simulationType  laminar;\n'),
'0/U': ('volVectorField', '0', f'''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform ({A * W:.10f} 0 0);   // exact value at t = 0: a w

boundaryField
{{
    piston       {{ type movingWallVelocity; value uniform (0 0 0); }}
    outlet       {{ type zeroGradient; }}
    walls        {{ type slip; }}
    frontAndBack {{ type empty; }}
}}
'''),
'0/p': ('volScalarField', '0', '''dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0;

boundaryField
{
    piston       { type zeroGradient; }
    outlet       { type fixedValue; value uniform 0; }
    walls        { type slip; }
    frontAndBack { type empty; }
}
'''),
'0/pointDisplacement': ('pointVectorField', '0', f'''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);

boundaryField
{{
    piston       {{ type oscillatingDisplacement; amplitude ({A} 0 0); omega {W:.10f}; value uniform (0 0 0); }}
    outlet       {{ type fixedValue; value uniform (0 0 0); }}
    walls        {{ type slip; }}
    frontAndBack {{ type empty; }}
}}
'''),
'system/controlDict': ('dictionary', 'system', '''application     pimpleFoam;
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         2;              // two piston periods
deltaT          0.01;           // tools/run_l7p01.sh sets 0.01 / N
writeControl    adjustable;
writeInterval   0.25;
purgeWrite      0;
writeFormat     ascii;
writePrecision  12;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  no;

functions
{
    probes
    {
        type            probes;
        libs            (sampling);
        writeControl    timeStep;
        fields          (U p);
        probeLocations  ( (1.5 0.25 0.05) (1.0 0.05 0.05) );
        fixedLocations  true;
    }
    pistonPressure
    {
        type            surfaceFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        regionType      patch;
        name            piston;
        operation       areaAverage;
        fields          (p);
        writeFields     false;
    }
    velocityRange
    {
        type            fieldMinMax;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        fields          (U);
        mode            component;
    }
}
'''),
'system/fvSchemes': ('dictionary', 'system', '''ddtSchemes      { default backward; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,U) Gauss linear; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes   { default corrected; }
'''),
'system/fvSolution': ('dictionary', 'system', '''solvers
{
    "pcorr.*"   { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }
    p           { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.01; }
    pFinal      { $p; relTol 0; }
    "U.*"       { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0; }
    "cellDisplacement.*" { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }
}

PIMPLE
{
    correctPhi          yes;
    moveMeshOuterCorrectors yes;
    nOuterCorrectors    2;
    nCorrectors         2;
    nNonOrthogonalCorrectors 0;
}
'''),
}

ALLRUN = '''#!/bin/sh
# L7-P01 piston in a slip channel, OpenFOAM ESI: blockMesh, preview the mesh motion (moveDynamicMesh), then pimpleFoam.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
# optional preview of the mesh motion alone (no flow): moveDynamicMesh -checkAMI is not needed here
pimpleFoam > log.solver 2>&1
touch case.foam
# probes: postProcessing/probes/0/U and p; piston pressure: postProcessing/pistonPressure/0/surfaceFieldValue.dat
'''


def main():
    for rel, (cls, loc, body) in FILES.items():
        p = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(head(cls, loc, rel.split('/')[-1]) + body + END)
    for name, text in (('Allrun', ALLRUN), ('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0.* [1-9]* constant/polyMesh postProcessing log.* case.foam\n')):
        p = os.path.join(OUT, name); open(p, 'w').write(text); os.chmod(p, 0o755)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
