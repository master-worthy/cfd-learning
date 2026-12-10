#!/usr/bin/env python3
"""Write the L7-P04 OpenFOAM ESI cases: a piston compressing air in a closed tube (1D, moving mesh).
  slowPiston: x_p = 0.25 (1 - cos(pi t / 0.05)) for t <= 0.05 s, then at rest (stroke 0.5 m in a 1 m tube).
              Exact (isentropic, uniform at the end): p = p0 2^1.4, T = T0 2^0.4; mass is conserved exactly.
  shockPiston: piston started impulsively at 100 m/s into air at rest; exact piston-driven shock (Rankine-Hugoniot).
Air: perfect gas, M = 28.96 kg/kmol, Cp = 1004.5 J/(kg K) (gamma = 1.4), inviscid (mu = 0). p0 = 1e5 Pa, T0 = 300 K.
The fluid mesh stretches with the piston (displacementLaplacian). Fluent does the same problem with dynamic layering;
OpenFOAM's layer addition (ESI layerAdditionRemoval) is tied to topology-changing meshes and is not used here.
Usage (repository root): python3 tools/make_l7p04_cases.py   (mesh size and time step are set by tools/run_l7p04.sh)
"""
import math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = '\n// ************************************************************************* //\n'


def head(cls, loc, obj):
    return f'''/*--------------------------------*- C++ -*----------------------------------*\\
  Piston compressing air in a closed tube - CFD Learning (MWI), L7-P04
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


def table(name):
    if name == 'slowPiston':
        rows = [(0.05 * k / 100, 0.25 * (1 - math.cos(math.pi * k / 100))) for k in range(101)] + [(1.0, 0.5)]
        end, dt, wi = 0.06, 5e-6, 0.01
    else:
        rows = [(0.0, 0.0), (1.0, 100.0)]
        end, dt, wi = 0.0015, 1e-6, 0.0005
    tab = '\n'.join(f'            ({t:.8g} ({x:.10g} 0 0))' for t, x in rows)
    return tab, end, dt, wi


def files(name):
    tab, end, dt, wi = table(name)
    return {
    'system/blockMeshDict': ('dictionary', 'system', '''scale 1;
nx 200;     // tools/run_l7p04.sh sets the count
vertices ( (0 0 0) (1 0 0) (1 0.01 0) (0 0.01 0) (0 0 0.01) (1 0 0.01) (1 0.01 0.01) (0 0.01 0.01) );
blocks ( hex (0 1 2 3 4 5 6 7) ($nx 1 1) simpleGrading (1 1 1) );
boundary
(
    piston  { type wall;  faces ( (0 4 7 3) ); }
    endWall { type wall;  faces ( (1 2 6 5) ); }
    sides   { type empty; faces ( (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7) ); }
);
'''),
    'constant/dynamicMeshDict': ('dictionary', 'constant', '''dynamicFvMesh   dynamicMotionSolverFvMesh;
motionSolverLibs (fvMotionSolvers);
motionSolver    displacementLaplacian;
displacementLaplacianCoeffs { diffusivity uniform; }
'''),
    'constant/thermophysicalProperties': ('dictionary', 'constant', '''thermoType
{
    type            hePsiThermo;
    mixture         pureMixture;
    transport       const;
    thermo          hConst;
    equationOfState perfectGas;
    specie          specie;
    energy          sensibleInternalEnergy;
}
mixture
{
    specie          { molWeight 28.96; }
    thermodynamics  { Cp 1004.5; Hf 0; }     // gamma = Cp / (Cp - R) = 1.4 with R = 8314.46 / 28.96
    transport       { mu 0; Pr 0.72; }       // inviscid: the exact answers have no friction or heat conduction
}
'''),
    'constant/turbulenceProperties': ('dictionary', 'constant', 'simulationType  laminar;\n'),
    '0/U': ('volVectorField', '0', '''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{
    piston  { type movingWallVelocity; value uniform (0 0 0); }
    endWall { type noSlip; }
    sides   { type empty; }
}
'''),
    '0/p': ('volScalarField', '0', '''dimensions      [1 -1 -2 0 0 0 0];
internalField   uniform 100000;
boundaryField
{
    piston  { type zeroGradient; }
    endWall { type zeroGradient; }
    sides   { type empty; }
}
'''),
    '0/T': ('volScalarField', '0', '''dimensions      [0 0 0 1 0 0 0];
internalField   uniform 300;
boundaryField
{
    piston  { type zeroGradient; }
    endWall { type zeroGradient; }
    sides   { type empty; }
}
'''),
    '0/pointDisplacement': ('pointVectorField', '0', f'''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{{
    piston
    {{
        type            uniformFixedValue;     // piston position x_p(t) from a table (linear between rows)
        uniformValue    table
        (
{tab}
        );
        value           uniform (0 0 0);
    }}
    endWall {{ type fixedValue; value uniform (0 0 0); }}
    sides   {{ type empty; }}
}}
'''),
    'system/controlDict': ('dictionary', 'system', f'''application     rhoPimpleFoam;
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {end};
deltaT          {dt};       // tools/run_l7p04.sh scales it with the mesh
writeControl    adjustable;
writeInterval   {wi};
writeFormat     ascii;
writePrecision  10;
timeFormat      general;
timePrecision   8;
runTimeModifiable true;
adjustTimeStep  no;

functions
{{
    average
    {{
        type            volFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        writeInterval   10;
        regionType      all;
        operation       volAverage;
        fields          (p T);
        writeFields     false;
    }}
    mass
    {{
        type            volFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        writeInterval   10;
        regionType      all;
        operation       volIntegrate;
        fields          (rho);
        writeFields     false;
    }}
    pistonFace
    {{
        type            surfaceFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        writeInterval   10;
        regionType      patch;
        name            piston;
        operation       areaAverage;
        fields          (p);
        writeFields     false;
    }}
}}
'''),
    'system/fvSchemes': ('dictionary', 'system', '''ddtSchemes      { default Euler; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      Gauss vanLeerV;
    div(phi,e)      Gauss vanLeer;
    div(phi,K)      Gauss vanLeer;
    div(phiv,p)     Gauss vanLeer;
    div(phid,p)     Gauss vanLeer;
    div(meshPhi,p)  Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes   { default corrected; }
'''),
    'system/fvSolution': ('dictionary', 'system', '''solvers
{
    "rho.*"     { solver diagonal; }
    "p.*"       { solver smoothSolver; smoother GaussSeidel; tolerance 1e-10; relTol 0; }
    "(U|e).*"   { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; }
    "cellDisplacement.*" { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0; }
}
PIMPLE
{
    transonic           yes;
    nOuterCorrectors    2;
    nCorrectors         2;
    nNonOrthogonalCorrectors 0;
    moveMeshOuterCorrectors yes;
}
'''),
    }


ALLRUN = '''#!/bin/sh
# L7-P04 piston in a closed tube, OpenFOAM ESI: blockMesh, rhoPimpleFoam with a stretching mesh.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
rhoPimpleFoam > log.solver 2>&1
touch case.foam
# volume averages of p and T: postProcessing/average/0/volFieldValue.dat; mass: postProcessing/mass/0/volFieldValue.dat
'''


def main():
    for name in ('slowPiston', 'shockPiston'):
        out = os.path.join(ROOT, 'cases/L7-P04/openfoam-esi', name)
        for rel, (cls, loc, body) in files(name).items():
            p = os.path.join(out, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w').write(head(cls, loc, rel.split('/')[-1]) + body + END)
        open(os.path.join(out, 'Allrun'), 'w').write(ALLRUN)
        open(os.path.join(out, 'Allclean'), 'w').write('#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0.* [1-9]* constant/polyMesh postProcessing log.* case.foam\n')
        print('wrote', out)


if __name__ == '__main__':
    main()
