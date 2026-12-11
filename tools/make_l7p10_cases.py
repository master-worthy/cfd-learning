#!/usr/bin/env python3
"""Write the L7-P10 OpenFOAM ESI case: the DFG 2D-1 cylinder moved up and back on an overset mesh.
Background: Cartesian channel 2.2 x 0.41 (cells 0.0075 m for x < 0.6, then graded to the outlet). Component: annulus around
the cylinder, R = 0.05 to 0.09 m, outer patch 'overset'. The component moves rigidly with the cylinder:
y_c(t) = 0.2 + h sin^2(pi t / 2) for t <= 2 s (h = 0.1 m, two radii, the move that broke smoothing in L7-P02), then rests.
After the flow settles (t = 8 s for C_D) the DFG 2D-1 values must come back. Foundation (openfoam.org) has no overset.
Usage (repository root): python3 tools/make_l7p10_cases.py   (variants by tools/run_l7p10.sh)
"""
import math, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'cases/L7-P10/openfoam-esi/oversetCylinder')
R, RO, XC, YC, DZ, H = 0.05, 0.09, 0.2, 0.2, 0.01, 0.1
END = '\n// ************************************************************************* //\n'
def head(cls, loc, obj):
    return f'''/*--------------------------------*- C++ -*----------------------------------*\\
  Cylinder moved on an overset mesh, DFG 2D-1 (Re = 20) - CFD Learning (MWI), L7-P10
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
def w(rel, cls, txt, base=D):
    p = os.path.join(base, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(head(cls, rel.split('/')[-2] if '/' in rel else '.', rel.split('/')[-1]) + txt + END)

def component():
    v = []
    for z in (0, DZ):
        for r in (R, RO):
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                v.append(f'    ({XC + r*math.cos(a):.10f} {YC + r*math.sin(a):.10f} {z})')
    idx = lambda z, ring, k: z * 8 + ring * 4 + (k % 4)
    bl, ed = [], []
    for k in range(4):
        bl.append(f'    hex ({idx(0,0,k)} {idx(0,1,k)} {idx(0,1,k+1)} {idx(0,0,k+1)} {idx(1,0,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(1,0,k+1)}) ($nr $nt 1) simpleGrading ($gr 1 1)')
        for z in (0, 1):
            for ring, r in ((0, R), (1, RO)):
                a = math.pi / 2 + k * math.pi / 2
                ed.append(f'    arc {idx(z,ring,k)} {idx(z,ring,k+1)} ({XC + r*math.cos(a):.10f} {YC + r*math.sin(a):.10f} {0 if z == 0 else DZ})')
    inner = ' '.join(f'({idx(0,0,k)} {idx(0,0,k+1)} {idx(1,0,k+1)} {idx(1,0,k)})' for k in range(4))
    outer = ' '.join(f'({idx(0,1,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(0,1,k+1)})' for k in range(4))
    fb = ' '.join(f'({idx(0,0,k)} {idx(0,0,k+1)} {idx(0,1,k+1)} {idx(0,1,k)}) ({idx(1,0,k)} {idx(1,1,k)} {idx(1,1,k+1)} {idx(1,0,k+1)})' for k in range(4))
    return f'''scale 1;
nt 24;      // cells per quarter round (component); tools/run_l7p10.sh multiplies by N
nr 6;       // cells from the cylinder to the overset boundary (about 0.0067 m, close to the background cells)
gr 1;       // radial grading (outer / inner cell); tools/run_l7p10.sh can refine the component
vertices
(
{chr(10).join(v)}
);
blocks
(
{chr(10).join(bl)}
);
edges
(
{chr(10).join(ed)}
);
boundary
(
    cylinder     {{ type wall;    faces ( {inner} ); }}
    overset      {{ type overset; faces ( {outer} ); }}
    frontAndBack {{ type empty;   faces ( {fb} ); }}
);
'''

BACKGROUND = f'''scale 1;
nx1 80;     // 0 < x < 0.6, cells of 0.0075 m; tools/run_l7p10.sh multiplies by N
nx2 80;     // 0.6 < x < 2.2, graded 4:1 towards the outlet
ny  55;     // 0.0075 m
vertices
(
    (0 0 0) (0.6 0 0) (2.2 0 0) (2.2 0.41 0) (0.6 0.41 0) (0 0.41 0)
    (0 0 {DZ}) (0.6 0 {DZ}) (2.2 0 {DZ}) (2.2 0.41 {DZ}) (0.6 0.41 {DZ}) (0 0.41 {DZ})
);
blocks
(
    hex (0 1 4 5 6 7 10 11) ($nx1 $ny 1) simpleGrading (1 1 1)
    hex (1 2 3 4 7 8 9 10) ($nx2 $ny 1) simpleGrading (4 1 1)
);
boundary
(
    inlet        {{ type patch; faces ( (0 6 11 5) ); }}
    outlet       {{ type patch; faces ( (2 3 9 8) ); }}
    walls        {{ type wall;  faces ( (0 1 7 6) (1 2 8 7) (5 11 10 4) (4 10 9 3) ); }}
    frontAndBack {{ type empty; faces ( (0 5 4 1) (1 4 3 2) (6 7 10 11) (7 8 9 10) ); }}
);
'''

def main():
    if os.path.isdir(os.path.dirname(D)): shutil.rmtree(os.path.dirname(D))
    C = os.path.join(os.path.dirname(D), 'cylinderMesh')
    w('system/blockMeshDict', 'dictionary', component(), C)
    for f in ('controlDict', 'fvSchemes', 'fvSolution'):
        w(f'system/{f}', 'dictionary', {'controlDict': 'application blockMesh;\nstartFrom startTime;\nstartTime 0;\nstopAt endTime;\nendTime 1;\ndeltaT 1;\nwriteControl timeStep;\nwriteInterval 1;\n', 'fvSchemes': 'ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\ndivSchemes { default none; }\nlaplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n', 'fvSolution': 'solvers {}\n'}[f], C)
    w('system/blockMeshDict', 'dictionary', BACKGROUND)
    w('system/topoSetDict', 'dictionary', '''actions
(
    { name c0; type cellSet; action new;    source regionToCell; insidePoints ((1.5 0.3 0.005)); }   // background
    { name c1; type cellSet; action new;    source cellToCell; set c0; }
    { name c1; type cellSet; action invert; }                                                       // component
);
''')
    w('system/setFieldsDict', 'dictionary', '''defaultFieldValues ( volScalarFieldValue zoneID 123 );
regions
(
    cellToCell { set c0; fieldValues ( volScalarFieldValue zoneID 0 ); }
    cellToCell { set c1; fieldValues ( volScalarFieldValue zoneID 1 ); }
);
''')
    w('system/setExprBoundaryFieldsDict', 'dictionary', '''U_inlet
{
    field   U;
    expressions
    (
        {
            patch      inlet;
            target     value;
            expression #{ vector(4*0.3*pos().y()*(0.41 - pos().y())/sqr(0.41), 0, 0) #};   // maximum 0.3, mean 0.2
        }
    );
}
''')
    tab = '\n'.join(f'            ({2*k/100:.4f} (0 {H*math.sin(math.pi*k/100)**2:.10f} 0))' for k in range(101)) + '\n            (100 (0 0 0))'
    cons = '    #includeEtc "caseDicts/setConstraintTypes"\n'
    w('0/U', 'volVectorField', f'''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{{
{cons}    overset      {{ type overset; }}
    inlet        {{ type fixedValue; value uniform (0 0 0); }}   // set by setExprBoundaryFields
    outlet       {{ type zeroGradient; }}
    walls        {{ type noSlip; }}
    cylinder     {{ type movingWallVelocity; value uniform (0 0 0); }}
}}
''')
    w('0/p', 'volScalarField', f'''dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0;
boundaryField
{{
{cons}    overset      {{ type overset; }}
    inlet        {{ type zeroGradient; }}
    outlet       {{ type fixedValue; value uniform 0; }}
    walls        {{ type zeroGradient; }}
    cylinder     {{ type zeroGradient; }}
}}
''')
    w('0/zoneID', 'volScalarField', f'''dimensions      [0 0 0 0 0 0 0];
internalField   uniform 0;
boundaryField
{{
{cons}    overset      {{ type overset; }}
    ".*"         {{ type zeroGradient; }}
}}
''')
    w('0/pointDisplacement', 'pointVectorField', f'''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{{
{cons}    overset      {{ patchType overset; type zeroGradient; }}
    cylinder
    {{
        type            uniformFixedValue;   // y_c - 0.2 = h sin^2(pi t / 2) for t <= 2 s, then 0
        uniformValue    table
        (
{tab}
        );
    }}
    "(inlet|outlet|walls)" {{ type uniformFixedValue; uniformValue (0 0 0); }}
}}
''')
    w('0/cellDisplacement', 'volVectorField', f'''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{{
{cons}    overset      {{ patchType overset; type zeroGradient; }}
    ".*"         {{ type cellMotion; value $internalField; }}
}}
''')
    w('constant/dynamicMeshDict', 'dictionary', '''dynamicFvMesh   dynamicOversetFvMesh;
motionSolverLibs (fvMotionSolvers);
solver          displacementLaplacian;     // the component mesh follows the cylinder rigidly (zero gradient at its overset edge)
displacementLaplacianCoeffs { diffusivity uniform 1; }
''')
    w('constant/transportProperties', 'dictionary', 'transportModel  Newtonian;\nnu              0.001;\n')
    w('constant/turbulenceProperties', 'dictionary', 'simulationType  laminar;\n')
    w('system/controlDict', 'dictionary', '''application     overPimpleDyMFoam;
libs            (overset);
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         8;
deltaT          1e-3;
adjustTimeStep  yes;
maxCo           0.5;
writeControl    adjustable;
writeInterval   1;
writeFormat     ascii;
writePrecision  10;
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
        patches         (cylinder);
        rho             rhoInf;
        rhoInf          1;
        CofR            (0.2 0.2 0);
        liftDir         (0 1 0);
        dragDir         (1 0 0);
        pitchAxis       (0 0 1);
        magUInf         0.2;
        lRef            0.1;
        Aref            0.001;
    }
    probes
    {
        type            patchProbes;     // the DFG points lie on the cylinder; a plain probe there may land in a background hole cell
        patches         (cylinder);
        libs            (sampling);
        writeControl    timeStep;
        fields          (p);
        probeLocations  ( (0.15 0.2 0.005) (0.25 0.2 0.005) );
    }
}
''')
    w('system/fvSchemes', 'dictionary', '''ddtSchemes      { default backward; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,U) Gauss linear; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes   { default corrected; }
oversetInterpolation { method inverseDistance; }
fluxRequired    { default no; pcorr; p; }
''')
    w('system/fvSolution', 'dictionary', '''solvers
{
    cellDisplacement { solver PCG; preconditioner DIC; tolerance 1e-10; relTol 0; maxIter 100; }
    "(p|pcorr)"     { solver PBiCGStab; preconditioner DILU; tolerance 1e-9; relTol 0.01; }
    "(p|pcorr)Final" { $p; relTol 0; }
    "U.*"           { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; }
}
PIMPLE
{
    momentumPredictor   true;
    correctPhi          false;
    oversetAdjustPhi    true;
    nOuterCorrectors    2;
    nCorrectors         2;
    nNonOrthogonalCorrectors 0;
    ddtCorr             true;
}
''')
    open(os.path.join(D, 'Allrun'), 'w').write('''#!/bin/sh
# L7-P10 cylinder moved on an overset mesh (DFG 2D-1), OpenFOAM ESI: component and background meshes, merge, zones, solve.
cd "${0%/*}" || exit 1
(cd ../cylinderMesh && blockMesh > log.blockMesh 2>&1)
blockMesh > log.blockMesh 2>&1
mergeMeshes . ../cylinderMesh -overwrite > log.mergeMeshes 2>&1
topoSet > log.topoSet 2>&1
setFields > log.setFields 2>&1
setExprBoundaryFields > log.setExprBoundaryFields 2>&1
checkMesh > log.checkMesh 2>&1
overPimpleDyMFoam > log.solver 2>&1
touch case.foam
# Cd, Cl: postProcessing/coeffs/0/coefficient.dat; probes: postProcessing/probes/0/p; cellTypes field: 0 calculated, 1 interpolated, 2 hole
''')
    print('wrote', D)

if __name__ == '__main__':
    main()
