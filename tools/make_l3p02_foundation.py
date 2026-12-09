#!/usr/bin/env python3
"""Write the L3-P02 Foundation (openfoam.org v13/v14) cases from the ESI ones: cases/L3-P02/openfoam-foundation/Ra1e3..Ra1e6.

ESI uses buoyantBoussinesqSimpleFoam (kinematic, alpha = 1, nu = 0.71, |g| up to 7.1e7). Foundation uses the fluid module
with the Boussinesq equation of state (rho0 = 1, T0 = 0.5, beta = 0.01), internal energy, Cv = 1000. With alpha = 1 the huge
gravity made the compressible pressure equation diverge at once, so the properties are scaled: mu = 7.1e-4 (nu), Pr = 0.71
(alpha = 1e-3) and |g| = Ra nu alpha / (beta dT L^3) = Ra * 7.1e-5. Ra and Pr are unchanged, so Nu is the same; velocities
are 1000 times smaller than in the ESI case (u* = u L / alpha = 1000 u). Cv = 1000 J/(kg K) keeps the kinetic energy
and pressure work terms of the fluid module's energy equation negligible against Cv dT (with Cv = 1 they shifted Nu
by about 1.5 % at Ra = 1e5 and made Ra = 1e6 diverge); alpha = mu/(rho0 Pr) does not depend on Cv. Same mesh, walls, schemes and tolerances.
Usage (repository root): python3 tools/make_l3p02_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L3-P02/openfoam-esi')
OUT = os.path.join(ROOT, 'cases/L3-P02/openfoam-foundation')
BANNER = '''/*--------------------------------*- C++ -*----------------------------------*\\
  Natural convection in a square cavity (de Vahl Davis) - CFD Learning (MWI), L3-P02
  OpenFOAM Foundation (openfoam.org) v13/v14 syntax
\\*---------------------------------------------------------------------------*/
'''
def head(cls, loc, obj):
    return BANNER + f'FoamFile\n{{\n    format      ascii;\n    class       {cls};\n    location    "{loc}";\n    object      {obj};\n}}\n// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n'
END = '\n// ************************************************************************* //\n'
def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(text)
WALLS = '''    hot          {hot}
    cold         {cold}
    adiabatic    {adi}
    frontAndBack {{ type empty; }}'''
def field(cls, obj, dims, internal, hot, cold, adi):
    return head(cls, '0', obj) + f'dimensions      {dims};\n\ninternalField   {internal};\n\nboundaryField\n{{\n' + WALLS.format(hot=hot, cold=cold, adi=adi) + '\n}\n' + END

for ra in ('Ra1e3', 'Ra1e4', 'Ra1e5', 'Ra1e6'):
    src, d = os.path.join(ESI, ra), os.path.join(OUT, ra)
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(os.path.join(d, 'system')); os.makedirs(os.path.join(d, 'constant')); os.makedirs(os.path.join(d, '0'))
    shutil.copy(os.path.join(src, 'system/blockMeshDict'), os.path.join(d, 'system/blockMeshDict'))
    Ra = float(ra[2:].replace('e', 'e'))
    g = f'value           (0 {-Ra*7.1e-5:.6g} 0);   // |g| = Ra nu alpha / (beta dT L^3) with nu 7.1e-4, alpha 1e-3, beta 0.01: Ra = {Ra:g}'
    w(os.path.join(d, 'constant/g'), head('uniformDimensionedVectorField', 'constant', 'g') + 'dimensions      [0 1 -2 0 0 0 0];\n' + g + '\n' + END)
    w(os.path.join(d, 'constant/momentumTransport'), head('dictionary', 'constant', 'momentumTransport') + 'simulationType  laminar;\n' + END)
    w(os.path.join(d, 'constant/physicalProperties'), head('dictionary', 'constant', 'physicalProperties') + '''thermoType
{
    type            heRhoThermo;
    mixture         pureMixture;
    transport       const;
    thermo          eConst;
    equationOfState Boussinesq;
    specie          specie;
    energy          sensibleInternalEnergy;   // not enthalpy: with Boussinesq h would carry p/rho, huge here (g ~ 1e6)
}

mixture
{
    specie          { molWeight 28.9; }
    equationOfState { rho0 1; T0 0.5; beta 0.01; }   // T0 = mean wall temperature, beta = 0.01 1/K (as ESI TRef, beta)
    thermodynamics  { Cv 1000; hf 0; }             // Boussinesq: Cp = Cv; large Cv makes K and p work negligible
    transport       { mu 7.1e-4; Pr 0.71; }          // nu = mu/rho0 = 7.1e-4, alpha = mu/(rho0 Pr) = 1e-3
}
''' + END)
    w(os.path.join(d, '0/T'), field('volScalarField', 'T', '[0 0 0 1 0 0 0]', 'uniform 0.5', '{ type fixedValue; value uniform 1; }', '{ type fixedValue; value uniform 0; }', '{ type zeroGradient; }'))
    w(os.path.join(d, '0/U'), field('volVectorField', 'U', '[0 1 -1 0 0 0 0]', 'uniform (0 0 0)', '{ type noSlip; }', '{ type noSlip; }', '{ type noSlip; }'))
    w(os.path.join(d, '0/p_rgh'), field('volScalarField', 'p_rgh', '[1 -1 -2 0 0 0 0]', 'uniform 0', '{ type fixedFluxPressure; value uniform 0; }', '{ type fixedFluxPressure; value uniform 0; }', '{ type fixedFluxPressure; value uniform 0; }'))
    w(os.path.join(d, '0/p'), field('volScalarField', 'p', '[1 -1 -2 0 0 0 0]', 'uniform 0', '{ type calculated; value uniform 0; }', '{ type calculated; value uniform 0; }', '{ type calculated; value uniform 0; }'))
    w(os.path.join(d, 'system/controlDict'), head('dictionary', 'system', 'controlDict') + '''solver          fluid;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         60000;  // stops earlier on residualControl

deltaT          1;
writeControl    timeStep;
writeInterval   60000;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{
    #includeFunc writeCellCentres
}
''' + END)
    w(os.path.join(d, 'system/fvSchemes'), head('dictionary', 'system', 'fvSchemes') + '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,e)      bounded Gauss linearUpwind grad(e);
    div(phi,(p|rho)) Gauss linear;
    div(phi,K)      bounded Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
''' + END)
    w(os.path.join(d, 'system/fvSolution'), head('dictionary', 'system', 'fvSolution') + '''solvers
{
    "rho.*" { solver diagonal; }
    p_rgh   { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.01; }
    "(U|e)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0.1; }
}

PIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 0;
    pRefCell        0;
    pRefValue       0;
    residualControl { p_rgh 1e-6; U 1e-7; e 1e-7; }   // as the ESI case (T there)
}

relaxationFactors
{
    fields    { p_rgh 0.7; }
    equations { U 0.5; e 0.7; }
}
''' + END)
    w(os.path.join(d, 'Allrun'), '''#!/bin/sh
# L3-P02 differentially heated cavity, OpenFOAM Foundation (fluid module, Boussinesq equation of state).
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
foamRun > log.solver 2>&1
foamPostProcess -func "graphUniform(start=(0.5 0 0.05), end=(0.5 1 0.05), nPoints=401, fields=(U T))" -latestTime > log.sample 2>&1
foamPostProcess -func "graphUniform(start=(0 0.5 0.05), end=(1 0.5 0.05), nPoints=401, fields=(U T))" -latestTime >> log.sample 2>&1
touch case.foam
grep "converged in" log.solver || echo "Not converged within endTime - check log.solver"
''')
    os.chmod(os.path.join(d, 'Allrun'), 0o755)
    w(os.path.join(d, 'Allclean'), '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* log.* case.foam postProcessing\n')
    os.chmod(os.path.join(d, 'Allclean'), 0o755)
    print('wrote', os.path.relpath(d, ROOT))
