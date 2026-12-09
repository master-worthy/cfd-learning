#!/usr/bin/env python3
"""Write the L3-P03 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L3-P03/openfoam-foundation/counterflow.

foamMultiRun with regionSolvers fluidA/fluidB = fluid, solid = solid (ESI: chtMultiRegionSimpleFoam). Plug flow is kept
with PIMPLE { flow no; } in the fluid regions (ESI: SIMPLE { frozenFlow yes; }); only the energy equations are solved,
steady (ddt steadyState, deltaT 1). Interfaces use coupledTemperature. Same mesh, properties and inlet temperatures.
Usage (repository root): python3 tools/make_l3p03_foundation.py
"""
import os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L3-P03/openfoam-esi/counterflow')
D = os.path.join(ROOT, 'cases/L3-P03/openfoam-foundation/counterflow')
BANNER = '''/*--------------------------------*- C++ -*----------------------------------*\\
  Counterflow heat exchanger (conjugate heat transfer) - CFD Learning (MWI), L3-P03
  OpenFOAM Foundation (openfoam.org) v13/v14 syntax
\\*---------------------------------------------------------------------------*/
'''
END = '\n// ************************************************************************* //\n'
def head(cls, loc, obj):
    return BANNER + f'FoamFile\n{{\n    format      ascii;\n    class       {cls};\n    location    "{loc}";\n    object      {obj};\n}}\n// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n'
def w(rel, text):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(text)

if os.path.isdir(D): shutil.rmtree(D)
os.makedirs(os.path.join(D, 'system'))
shutil.copy(os.path.join(ESI, 'system/blockMeshDict'), os.path.join(D, 'system/blockMeshDict'))
w('system/controlDict', head('dictionary', 'system', 'controlDict') + '''regionSolvers
{
    fluidA          fluid;
    solid           solid;
    fluidB          fluid;
}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         1000;           // steady iterations; tools/run_l3p03_foundation.sh uses 1000 N
deltaT          1;
writeControl    timeStep;
writeInterval   1000;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
''' + END)
w('system/fvSolution', head('dictionary', 'system', 'fvSolution') + 'PIMPLE\n{\n    nOuterCorrectors 1;\n}\n' + END)
SCHEMES = '''ddtSchemes      {{ default steadyState; }}
gradSchemes     {{ default Gauss linear; }}
divSchemes
{{
    default         none;
{div}
}}
laplacianSchemes     {{ default Gauss linear corrected; }}
interpolationSchemes {{ default linear; }}
snGradSchemes        {{ default corrected; }}
'''
for f, inlet, tin, outlet, wallp in (('fluidA', 'inA', 350, 'outA', 'wallA'), ('fluidB', 'inB', 300, 'outB', 'wallB')):
    ux = 0.001 if f == 'fluidA' else -0.001
    w(f'constant/{f}/physicalProperties', head('dictionary', f'constant/{f}', 'physicalProperties') + '''thermoType
{
    type            heRhoThermo;
    mixture         pureMixture;
    transport       const;
    thermo          hConst;
    equationOfState rhoConst;
    specie          specie;
    energy          sensibleEnthalpy;
}

mixture
{
    specie          { molWeight 18; }
    equationOfState { rho 1000; }
    thermodynamics  { Cp 4000; hf 0; }
    transport       { mu 1e-3; Pr 6.666666666667; }    // k = mu Cp / Pr = 0.6 W/(m K)
}
''' + END)
    w(f'constant/{f}/momentumTransport', head('dictionary', f'constant/{f}', 'momentumTransport') + 'simulationType  laminar;\n' + END)
    w(f'constant/{f}/g', head('uniformDimensionedVectorField', f'constant/{f}', 'g') + 'dimensions      [0 1 -2 0 0 0 0];\nvalue           (0 0 0);\n' + END)
    w(f'system/{f}/fvSchemes', head('dictionary', f'system/{f}', 'fvSchemes') + SCHEMES.format(div='''    div(phi,U)      bounded Gauss upwind;
    div(phi,h)      bounded Gauss linearUpwind grad(h);
    div(phi,K)      bounded Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;'''))
    w(f'system/{f}/fvSolution', head('dictionary', f'system/{f}', 'fvSolution') + '''solvers
{
    "rho.*"  { solver diagonal; }
    p_rgh    { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.01; }
    "(U|h)"  { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0.01; }
}

PIMPLE
{
    flow            no;     // plug flow: the uniform velocity is kept, only the energy equation is solved
    momentumPredictor no;
}

relaxationFactors { equations { h 1; } }
''' + END)
    other = 'solid'
    w(f'0/{f}/T', head('volScalarField', f'0/{f}', 'T') + f'''dimensions      [0 0 0 1 0 0 0];

internalField   uniform 325;

boundaryField
{{
    {inlet}           {{ type fixedValue; value uniform {tin}; }}
    {outlet}          {{ type zeroGradient; }}
    {wallp}         {{ type zeroGradient; }}
    {f}_to_solid {{ type coupledTemperature; value uniform 325; }}
    frontAndBack  {{ type empty; }}
}}
''' + END)
    w(f'0/{f}/U', head('volVectorField', f'0/{f}', 'U') + f'''dimensions      [0 1 -1 0 0 0 0];

internalField   uniform ({ux:g} 0 0);

boundaryField
{{
    {inlet}           {{ type fixedValue; value uniform ({ux:g} 0 0); }}
    {outlet}          {{ type zeroGradient; }}
    {wallp}         {{ type slip; }}
    {f}_to_solid {{ type slip; }}
    frontAndBack  {{ type empty; }}
}}
''' + END)
    for fld, bc in (('p_rgh', f'    {outlet}          {{ type fixedValue; value uniform 1e5; }}\n    ".*"          {{ type zeroGradient; }}'),
                    ('p', '    ".*"          { type calculated; value uniform 1e5; }')):
        w(f'0/{f}/{fld}', head('volScalarField', f'0/{f}', fld) + f'dimensions      [1 -1 -2 0 0 0 0];\n\ninternalField   uniform 1e5;\n\nboundaryField\n{{\n{bc}\n    frontAndBack  {{ type empty; }}\n}}\n' + END)
w('constant/solid/physicalProperties', head('dictionary', 'constant/solid', 'physicalProperties') + '''thermoType
{
    type            heSolidThermo;
    mixture         pureMixture;
    transport       constIsoSolid;
    thermo          eConst;
    equationOfState rhoConst;
    specie          specie;
    energy          sensibleInternalEnergy;
}

mixture
{
    specie          { molWeight 50; }
    transport       { kappa 15; }                      // stainless steel
    thermodynamics  { hf 0; Cv 500; }
    equationOfState { rho 8000; }
}
''' + END)
w('system/solid/fvSchemes', head('dictionary', 'system/solid', 'fvSchemes') + SCHEMES.format(div=''))
w('system/solid/fvSolution', head('dictionary', 'system/solid', 'fvSolution') + '''solvers
{
    e { solver PCG; preconditioner DIC; tolerance 1e-12; relTol 0.01; }
}

PIMPLE
{
    nNonOrthogonalCorrectors 0;
}

relaxationFactors { equations { e 1; } }
''' + END)
w('0/solid/T', head('volScalarField', '0/solid', 'T') + '''dimensions      [0 0 0 1 0 0 0];

internalField   uniform 325;

boundaryField
{
    solidEnds        { type zeroGradient; }
    "solid_to_.*"    { type coupledTemperature; value uniform 325; }
    frontAndBack     { type empty; }
}
''' + END)
w('Allrun', '''#!/bin/sh
# L3-P03 counterflow exchanger, OpenFOAM Foundation: foamMultiRun (fluid, solid, fluid), energy only.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
foamMultiRun > log.solver 2>&1
foamPostProcess -region fluidA -func writeCellCentres -latestTime > log.cc 2>&1
foamPostProcess -region solid -func writeCellCentres -latestTime >> log.cc 2>&1
foamPostProcess -region fluidB -func writeCellCentres -latestTime >> log.cc 2>&1
touch case.foam
''')
os.chmod(os.path.join(D, 'Allrun'), 0o755)
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh constant/*/polyMesh [1-9]* log.* case.foam postProcessing\n')
os.chmod(os.path.join(D, 'Allclean'), 0o755)
print('wrote', os.path.relpath(D, ROOT))
