#!/usr/bin/env python3
"""Write the L3-P01 Foundation (openfoam.org v13/v14) cases from the ESI ones: cases/L3-P01/openfoam-foundation/{cwt,chf}.

Foundation has no setExprFields, so the Poiseuille velocity is imposed at the inlet with a fixedProfile polynomial
u = 2 Ub (1 - (r/R)^2) and the steady laminar flow is solved with foamRun (incompressibleFluid); it stays parabolic.
T is solved in the same run by the scalarTransport function object (D = alpha = 0.01, Pe_D = 100).
Mesh, T boundary conditions and the T scheme are those of the ESI case. Usage: python3 tools/make_l3p01_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L3-P01/openfoam-esi')
P03 = os.path.join(ROOT, 'cases/L1-P03/openfoam-foundation/developing')
OUT = os.path.join(ROOT, 'cases/L3-P01/openfoam-foundation')
BANNER = '''/*--------------------------------*- C++ -*----------------------------------*\\
  Laminar heated pipe (axisymmetric wedge) - CFD Learning (MWI), L3-P01
  OpenFOAM Foundation (openfoam.org) v13/v14 syntax
\\*---------------------------------------------------------------------------*/
'''
def head(cls, loc, obj):
    return BANNER + f'FoamFile\n{{\n    format      ascii;\n    class       {cls};\n    location    "{loc}";\n    object      {obj};\n}}\n// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n'
END = '\n// ************************************************************************* //\n'
def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(text)

for case in ('cwt', 'chf'):
    d = os.path.join(OUT, case)
    if os.path.isdir(d): shutil.rmtree(d)
    shutil.copytree(os.path.join(P03, 'constant'), os.path.join(d, 'constant'))
    for f in ('fvSolution',):
        shutil.copy(os.path.join(P03, 'system', f), os.path.join(d, 'system', f)) if os.path.isdir(os.path.join(d, 'system')) else (os.makedirs(os.path.join(d, 'system')), shutil.copy(os.path.join(P03, 'system', f), os.path.join(d, 'system', f)))
    shutil.copy(os.path.join(ESI, case, 'system/blockMeshDict'), os.path.join(d, 'system/blockMeshDict'))
    shutil.copy(os.path.join(ESI, case, '0/T'), os.path.join(d, '0/T')) if os.path.isdir(os.path.join(d, '0')) else (os.makedirs(os.path.join(d, '0')), shutil.copy(os.path.join(ESI, case, '0/T'), os.path.join(d, '0/T')))
    # physicalProperties: nu 0.01 (Re 100, Pr 1); the developed Nu does not depend on Re
    pp = open(os.path.join(d, 'constant/physicalProperties')).read()
    pp = re.sub(r'nu\s+[^;]+;', 'nu              0.01;   // Re_D = 100, Pr = nu/alpha = 1', pp)
    open(os.path.join(d, 'constant/physicalProperties'), 'w').write(pp)
    w(os.path.join(d, '0/U'), head('volVectorField', '0', 'U') + '''dimensions      [0 1 -1 0 0 0 0];

internalField   uniform (1 0 0);

boundaryField
{
    inlet
    {
        type            fixedProfile;     // u = 2 Ub (1 - (y/R)^2) = 2 - 8 y^2, Ub = 1, R = 0.5
        profile         polynomial ((2 0 0) (0 0 0) (-8 0 0));   // coefficients of y^0, y^1, y^2 (v13/v14 Function1 syntax)
        direction       (0 1 0);
        origin          0;
    }
    outlet { type zeroGradient; }
    wall   { type noSlip; }
    front  { type wedge; }
    back   { type wedge; }
}
''' + END)
    w(os.path.join(d, '0/p'), head('volScalarField', '0', 'p') + '''dimensions      [0 2 -2 0 0 0 0];

internalField   uniform 0;

boundaryField
{
    inlet  { type zeroGradient; }
    outlet { type fixedValue; value uniform 0; }
    wall   { type zeroGradient; }
    front  { type wedge; }
    back   { type wedge; }
}
''' + END)
    w(os.path.join(d, 'system/controlDict'), head('dictionary', 'system', 'controlDict') + '''solver          incompressibleFluid;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         5000;   // stops earlier on residualControl (p); T is solved every iteration with the flow

deltaT          1;
writeControl    timeStep;
writeInterval   5000;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{
    #includeFunc scalarTransport(T, diffusivity=constant, D=0.01)   // alpha: Pe_D = Ub D / alpha = 100
    #includeFunc writeCellCentres
}
''' + END)
    w(os.path.join(d, 'system/fvSchemes'), head('dictionary', 'system', 'fvSchemes') + '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,T)      bounded Gauss linearUpwind grad(T);
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
''' + END)
    fs = open(os.path.join(d, 'system/fvSolution')).read()
    fs = fs.replace('    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }',
                    '    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }\n    T { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 5000; }')
    fs = re.sub(r'residualControl \{[^}]*\}[^\n]*', 'residualControl { p 1e-10; }  // U left out: Uz is zero on a wedge, its scaled residual is round-off noise', fs)
    open(os.path.join(d, 'system/fvSolution'), 'w').write(fs)
    w(os.path.join(d, 'Allrun'), '''#!/bin/sh
# L3-P01 laminar heated pipe, OpenFOAM Foundation (openfoam.org v13/v14): steady Poiseuille flow with a parabolic
# inlet (fixedProfile) and T by the scalarTransport function object, one foamRun.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
foamRun > log.solver 2>&1
touch case.foam
grep "converged in" log.solver || echo "Ran to endTime - check log.solver"
''')
    os.chmod(os.path.join(d, 'Allrun'), 0o755)
    w(os.path.join(d, 'Allclean'), '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* log.* case.foam postProcessing\n')
    os.chmod(os.path.join(d, 'Allclean'), 0o755)
    print('wrote', os.path.relpath(d, ROOT))
