#!/usr/bin/env python3
"""Write the L5-P04 OpenFOAM case: liquid-fluidised bed of glass beads in water, two-fluid (Eulerian) model with the
Wen-Yu drag law, twoPhaseEulerFoam. 1D column (one cell across, slip side walls), 0.6 m tall; packed bed 0.2 m at
alpha 0.6; water enters at the bottom at 0.04 m/s superficial. Reference: exact steady bed in tools/l5p04_exact.py.
Cells along the column (60 N) are set by tools/run_l5p04.sh.
Usage (repository root): python tools/make_l5p04_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L5-P04/openfoam-esi/fluidisedBed')
TITLE = 'Liquid-fluidised bed (two-fluid model) - CFD Learning (MWI), L5-P04'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 1;

// 1D column: x across (one cell, 0.05 m), y up (0.6 m), z one cell (empty)
vertices ( (0 0 0) (0.05 0 0) (0.05 0.6 0) (0 0.6 0) (0 0 0.05) (0.05 0 0.05) (0.05 0.6 0.05) (0 0.6 0.05) );

blocks ( hex (0 1 2 3 4 5 6 7) (1 60 1) simpleGrading (1 1 1) );    // tools/run_l5p04.sh sets 60 N cells along y

boundary
(
    inlet  { type patch; faces ( (0 1 5 4) ); }
    outlet { type patch; faces ( (3 7 6 2) ); }
    walls  { type wall;  faces ( (0 4 7 3) (1 2 6 5) ); }
);

defaultPatch { name frontAndBack; type empty; }
'''

PHASE = '''phases          (particles water);

particles
{
    diameterModel   constant;
    constantCoeffs  { d 1e-3; }
    alphaMax        0.62;
    residualAlpha   1e-6;
}

water
{
    diameterModel   constant;
    constantCoeffs  { d 1; }
    residualAlpha   0;
}

blending
{
    default { type none; continuousPhase water; }
}

sigma ( (particles and water) 0 );

aspectRatio ( );

drag
(
    (particles in water)
    {
        type            WenYu;
        residualRe      1e-3;
        swarmCorrection { type none; }
    }
);

virtualMass
(
    (particles in water) { type constantCoefficient; Cvm 0.5; }
);

heatTransfer
(
    (particles in water) { type RanzMarshall; residualAlpha 1e-3; }
);

lift ( );

wallLubrication ( );

turbulentDispersion ( );

pMin            10000;
'''


def thermo(rho, mu, cp, mw):
    return f'''thermoType
{{
    type            heRhoThermo;
    mixture         pureMixture;
    transport       const;
    thermo          hConst;
    equationOfState rhoConst;
    specie          specie;
    energy          sensibleInternalEnergy;
}}

mixture
{{
    specie          {{ molWeight {mw}; }}
    equationOfState {{ rho {rho}; }}
    thermodynamics  {{ Cp {cp}; Hf 0; }}
    transport       {{ mu {mu}; Pr 1; }}
}}
'''


TURB_P = '''simulationType  RAS;

RAS
{
    RASModel        phasePressure;    // particle pressure only near packing (alphaMax); no particle viscosity
    turbulence      on;
    printCoeffs     on;

    phasePressureCoeffs
    {
        preAlphaExp     500;
        expMax          1000;
        alphaMax        0.62;
        g0              1000;
    }
}
'''

G = 'dimensions      [0 1 -2 0 0 0 0];\n\nvalue           (0 -9.81 0);\n'


def field(dims, internal, inlet, outlet, walls, extra=''):
    return f'''dimensions      {dims};
{extra}
internalField   {internal};

boundaryField
{{
    inlet        {{ {inlet} }}
    outlet       {{ {outlet} }}
    walls        {{ {walls} }}
    frontAndBack {{ type empty; }}
}}
'''


FIELDS = {
    'alpha.particles': field('[0 0 0 0 0 0 0]', 'uniform 0', 'type zeroGradient;', 'type zeroGradient;', 'type zeroGradient;'),
    'alpha.water': field('[0 0 0 0 0 0 0]', 'uniform 1', 'type zeroGradient;', 'type inletOutlet; phi phi.water; inletValue uniform 1; value uniform 1;', 'type zeroGradient;'),
    'U.water': field('[0 1 -1 0 0 0 0]', 'uniform (0 0.04 0)',
                     'type interstitialInletVelocity; inletVelocity uniform (0 0.04 0); alpha alpha.water; value uniform (0 0.04 0);',
                     'type pressureInletOutletVelocity; phi phi.water; value uniform (0 0.04 0);', 'type slip;'),
    'U.particles': field('[0 1 -1 0 0 0 0]', 'uniform (0 0 0)', 'type fixedValue; value uniform (0 0 0);',
                         'type fixedValue; value uniform (0 0 0);', 'type slip;'),
    'T.water': field('[0 0 0 1 0 0 0]', 'uniform 300', 'type fixedValue; value uniform 300;',
                     'type inletOutlet; phi phi.water; inletValue uniform 300; value uniform 300;', 'type zeroGradient;'),
    'T.particles': field('[0 0 0 1 0 0 0]', 'uniform 300', 'type zeroGradient;', 'type zeroGradient;', 'type zeroGradient;'),
    'p': field('[1 -1 -2 0 0 0 0]', 'uniform 1e5', 'type calculated; value uniform 1e5;', 'type calculated; value uniform 1e5;', 'type calculated; value uniform 1e5;'),
    'p_rgh': field('[1 -1 -2 0 0 0 0]', 'uniform 1e5', 'type fixedFluxPressure; value uniform 1e5;',
                   'type prghPressure; p uniform 1e5; value uniform 1e5;', 'type fixedFluxPressure; value uniform 1e5;'),
    'nut.particles': field('[0 2 -1 0 0 0 0]', 'uniform 0', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;'),
    'alphat.particles': field('[1 -1 -1 0 0 0 0]', 'uniform 0', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;'),
    'Theta.particles': field('[0 2 -2 0 0 0 0]', 'uniform 0', 'type fixedValue; value uniform 1e-4;', 'type zeroGradient;', 'type zeroGradient;', 'referenceLevel  1e-4;\n'),
}

SETF = '''defaultFieldValues
(
    volScalarFieldValue alpha.water 1
    volScalarFieldValue alpha.particles 0
);

regions
(
    boxToCell       // packed bed, 0.2 m at alpha 0.6: 0.12 m of solid per unit area
    {
        box (-1 0 -1) (1 0.2 1);
        fieldValues
        (
            volScalarFieldValue alpha.water 0.4
            volScalarFieldValue alpha.particles 0.6
        );
    }
);
'''

SCHEMES = '''ddtSchemes      { default Euler; }

gradSchemes     { default Gauss linear; }

divSchemes
{
    default                         none;
    "div\\(phi,alpha.*\\)"            Gauss vanLeer;
    "div\\(phir,alpha.*\\)"           Gauss vanLeer;
    "div\\(alphaRhoPhi.*,U.*\\)"      Gauss limitedLinearV 1;
    "div\\(phi.*,U.*\\)"              Gauss limitedLinearV 1;
    "div\\(alphaRhoPhi.*,(h|e).*\\)"  Gauss limitedLinear 1;
    "div\\(alphaRhoPhi.*,K.*\\)"      Gauss limitedLinear 1;
    "div\\(alphaPhi.*,p\\)"           Gauss limitedLinear 1;
    div((((alpha.water*thermo:rho.water)*nuEff.water)*dev2(T(grad(U.water))))) Gauss linear;
    div((((thermo:rho.particles*nut.particles)*dev2(T(grad(U.particles))))+(((thermo:rho.particles*lambda.particles)*div(phi.particles))*I))) Gauss linear;
}

laplacianSchemes { default Gauss linear uncorrected; bounded Gauss linear uncorrected; }

interpolationSchemes { default linear; }

snGradSchemes   { default uncorrected; bounded uncorrected; }
'''

SOLUTION = '''solvers
{
    "alpha.*"
    {
        nAlphaCorr      1;
        nAlphaSubCycles 2;
        smoothLimiter   0.1;
        implicitPhasePressure yes;
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-9;
        relTol          0;
        minIter         1;
    }
    p_rgh
    {
        solver          PCG;
        preconditioner  DIC;
        tolerance       1e-9;
        relTol          0;
    }
    p_rghFinal          { $p_rgh; relTol 0; }
    "U.*"               { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-7; relTol 0; minIter 1; }
    "(h|e).*"           { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-7; relTol 0; minIter 1; }
    "Theta.*"           { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-7; relTol 0; minIter 1; }
}

PIMPLE
{
    nOuterCorrectors    3;
    nCorrectors         2;
    nNonOrthogonalCorrectors 0;
}

relaxationFactors
{
    equations { ".*" 1; }
}
'''

CONTROL = '''application     twoPhaseEulerFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         30;
deltaT          1e-3;
adjustTimeStep  yes;
maxCo           0.25;
maxDeltaT       2e-3;       // tools/run_l5p04.sh scales it with the mesh

writeControl    adjustableRunTime;
writeInterval   0.5;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable yes;

functions
{
    pIn             // p on the inlet and outlet: bed pressure drop = p_in - p_out - rho_water g (0.6 m)
    {
        type            surfaceFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        writeInterval   20;
        log             false;
        regionType      patch;
        name            inlet;
        operation       areaAverage;
        fields          (p);
        writeFields     false;
    }
    pOut
    {
        $pIn;
        name            outlet;
    }
    solids          // solid volume per unit area (check of mass conservation) and bed height moments
    {
        type            volFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        writeInterval   20;
        log             false;
        regionType      all;
        operation       volIntegrate;
        fields          (alpha.particles);
        writeFields     false;
    }
}
'''

ALLRUN = '''#!/bin/sh
cd "${0%/*}" || exit
. ${WM_PROJECT_DIR:?}/bin/tools/RunFunctions
rm -rf 0 && cp -r 0.orig 0
runApplication blockMesh
runApplication setFields
runApplication twoPhaseEulerFoam
mv log.twoPhaseEulerFoam log.solver
'''


def main():
    w = lambda rel, cls, obj, body: write(os.path.join(OUT, rel), h(cls, os.path.dirname(rel) or '.', obj) + body + END)
    w('system/blockMeshDict', 'dictionary', 'blockMeshDict', BM)
    w('system/controlDict', 'dictionary', 'controlDict', CONTROL)
    w('system/fvSchemes', 'dictionary', 'fvSchemes', SCHEMES)
    w('system/fvSolution', 'dictionary', 'fvSolution', SOLUTION)
    w('system/setFieldsDict', 'dictionary', 'setFieldsDict', SETF)
    w('constant/phaseProperties', 'dictionary', 'phaseProperties', PHASE)
    w('constant/thermophysicalProperties.particles', 'dictionary', 'thermophysicalProperties.particles', thermo(2500, 0, 840, 100))
    w('constant/thermophysicalProperties.water', 'dictionary', 'thermophysicalProperties.water', thermo(1000, 1e-3, 4181, 18))
    w('constant/turbulenceProperties.particles', 'dictionary', 'turbulenceProperties.particles', TURB_P)
    w('constant/turbulenceProperties.water', 'dictionary', 'turbulenceProperties.water', 'simulationType  laminar;\n')
    w('constant/g', 'uniformDimensionedVectorField', 'g', G)
    for name, body in FIELDS.items():
        cls = 'volVectorField' if name.startswith('U.') else 'volScalarField'
        w(f'0.orig/{name}', cls, name, body)
    write(os.path.join(OUT, 'Allrun'), ALLRUN); os.chmod(os.path.join(OUT, 'Allrun'), 0o755)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
