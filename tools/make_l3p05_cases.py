#!/usr/bin/env python3
"""Write the L3-P05 OpenFOAM case: radiation in a square enclosure (2D, infinitely long square duct) with black walls and
a transparent medium. Bottom wall 1000 K, the other three 300 K. Reference: exact 2D view factors (tools/l3p05_exact.py).
Solver: buoyantSimpleFoam with gravity zero and the fluid at rest, only to drive the fvDOM radiation model (absorption 0).
Mesh n x n (default 40) and nPhi rays per quadrant (default 4) are set by tools/run_l3p05.sh.
Usage (repository root): python tools/make_l3p05_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L3-P05/openfoam-esi/enclosure')
TITLE = 'Radiation in a square enclosure (black walls, transparent medium) - CFD Learning (MWI), L3-P05'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 1;

vertices ( (0 0 0) (1 0 0) (1 1 0) (0 1 0) (0 0 0.1) (1 0 0.1) (1 1 0.1) (0 1 0.1) );

blocks ( hex (0 1 2 3 4 5 6 7) (40 40 1) simpleGrading (1 1 1) );   // tools/run_l3p05.sh sets n x n

boundary
(
    hot    { type wall; faces ( (0 1 5 4) ); }    // y = 0, 1000 K
    top    { type wall; faces ( (3 7 6 2) ); }    // y = 1, 300 K
    left   { type wall; faces ( (0 4 7 3) ); }    // x = 0, 300 K
    right  { type wall; faces ( (1 2 6 5) ); }    // x = 1, 300 K
);

defaultPatch { name frontAndBack; type empty; }
'''


def fld(dims, init, hot, cold):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    hot          {{ {hot} }}
    "(top|left|right)" {{ {cold} }}
    frontAndBack {{ type empty; }}
}}
'''


RAD = '''radiation       on;

radiationModel  fvDOM;

fvDOMCoeffs
{
    nPhi        4;      // rays per quadrant in the plane (2D: 4 nPhi rays in all); tools/run_l3p05.sh varies it
    nTheta      1;      // not used in 2D
    tolerance   1e-8;
    maxIter     5;      // black walls: one sweep of the rays is exact; a few are allowed
}

solverFreq      1;

absorptionEmissionModel constantAbsorptionEmission;

constantAbsorptionEmissionCoeffs
{
    absorptivity    absorptivity    [ m^-1 ]         0;     // transparent medium
    emissivity      emissivity      [ m^-1 ]         0;
    E               E               [ kg m^-1 s^-3 ] 0;
}

scatterModel    none;

sootModel       none;
'''

BRP = '''".*"
{
    type            lookup;
    emissivity      1.0;        // black walls
    absorptivity    1.0;
    transmissivity  0.0;
}
'''

THERMO = '''thermoType
{
    type            heRhoThermo;
    mixture         pureMixture;
    transport       const;
    thermo          hConst;
    equationOfState perfectGas;
    specie          specie;
    energy          sensibleEnthalpy;
}

pRef            100000;

mixture
{
    specie          { molWeight 28.9; }
    thermodynamics  { Cp 1000; Hf 0; }
    transport       { mu 1.8e-05; Pr 0.7; }
}
'''

SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss upwind;
    div(phi,K)      bounded Gauss upwind;
    div(phi,h)      bounded Gauss upwind;
    div(Ji,Ii_h)    bounded Gauss linearUpwind grad(Ii_h);
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    p_rgh   { solver PCG; preconditioner DIC; tolerance 1e-8; relTol 0.01; }
    Ii      { solver PBiCG; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 2000; }
    "(U|h)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol 0.1; }
}

SIMPLE
{
    momentumPredictor no;
    nNonOrthogonalCorrectors 0;
    pRefCell        0;
    pRefValue       100000;
}

relaxationFactors
{
    fields    { rho 1.0; p_rgh 0.7; }
    equations { U 0.2; h 0.2; "ILambda.*" 1; }
}
'''

CONTROL = '''application     buoyantSimpleFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         5;              // the radiation field is solved to 1e-8 in every iteration; a few iterations suffice
deltaT          1;
writeControl    timeStep;
writeInterval   5;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''

ALLRUN = '''#!/bin/sh
# L3-P05 radiation in a square enclosure, OpenFOAM ESI: blockMesh, buoyantSimpleFoam (fluid at rest, g = 0) driving fvDOM.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
buoyantSimpleFoam > log.solver 2>&1
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
echo "wall radiative flux: field qr in the last time directory (negative = absorbed by the wall); tools/plot_l3p05.py"
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/T', h('volScalarField', '0', 'T') + fld('[0 0 0 1 0 0 0]', '300', 'type fixedValue; value uniform 1000;', 'type fixedValue; value uniform 300;') + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type noSlip;', 'type noSlip;') + END)
    ffp = 'type fixedFluxPressure; value uniform 100000;'
    write(f'{d}/0/p_rgh', h('volScalarField', '0', 'p_rgh') + fld('[1 -1 -2 0 0 0 0]', '100000', ffp, ffp) + END)
    cal = 'type calculated; value uniform 100000;'
    write(f'{d}/0/p', h('volScalarField', '0', 'p') + fld('[1 -1 -2 0 0 0 0]', '100000', cal, cal) + END)
    gd = 'type greyDiffusiveRadiation; value uniform 0;'
    write(f'{d}/0/IDefault', h('volScalarField', '0', 'IDefault') + fld('[1 0 -3 0 0 0 0]', '0', gd, gd) + END)
    write(f'{d}/constant/radiationProperties', h('dictionary', 'constant', 'radiationProperties') + RAD + END)
    write(f'{d}/constant/boundaryRadiationProperties', h('dictionary', 'constant', 'boundaryRadiationProperties') + BRP + END)
    write(f'{d}/constant/thermophysicalProperties', h('dictionary', 'constant', 'thermophysicalProperties') + THERMO + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/constant/g', h('uniformDimensionedVectorField', 'constant', 'g') + 'dimensions      [0 1 -2 0 0 0 0];\nvalue           (0 0 0);     // no buoyancy: the gas stays at rest\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L3-P05 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
