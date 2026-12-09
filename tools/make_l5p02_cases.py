#!/usr/bin/env python3
"""Write the L5-P02 OpenFOAM case: 2D rising bubble, test case 1 of the FEATFLOW bubble benchmark (Hysing et al.).
Domain 1 x 2, bubble radius 0.25 centred at (0.5, 0.5); rho 1000 / 100, mu 10 / 1, g = 0.98, sigma = 24.5; no slip at top and
bottom, free slip on the side walls; t = 0 to 3. interFoam (VOF with interface compression); the bubble phase is the primary
phase (alpha.bubble = 1 inside), initialised with exact cell volume fractions by setAlphaField.
Benchmark quantities per time step by function objects: bubble area int(alpha), int(alpha y), int(alpha v) (exprField + volFieldValue);
circularity from the written alpha fields (every 0.02) by tools/plot_l5p02.py.
Mesh factor N: 40N x 80N cells (tools/run_l5p02.sh). Usage (repository root): python tools/make_l5p02_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L5-P02/openfoam-esi/bubble')
TITLE = '2D rising bubble (benchmark test case 1) - CFD Learning (MWI), L5-P02'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 1;

vertices ( (0 0 0) (1 0 0) (1 2 0) (0 2 0) (0 0 0.01) (1 0 0.01) (1 2 0.01) (0 2 0.01) );

blocks ( hex (0 1 2 3 4 5 6 7) (40 80 1) simpleGrading (1 1 1) );   // N = 1; tools/run_l5p02.sh multiplies by N

boundary
(
    bottom { type wall; faces ( (0 1 5 4) ); }
    top    { type wall; faces ( (3 7 6 2) ); }
    sides  { type wall; faces ( (0 4 7 3) (1 2 6 5) ); }
);

defaultPatch { name frontAndBack; type empty; }
'''


def fld(dims, init, bottom, top, sides):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    bottom       {{ {bottom} }}
    top          {{ {top} }}
    sides        {{ {sides} }}
    frontAndBack {{ type empty; }}
}}
'''


TRANSPORT = '''phases          (bubble liquid);

bubble                  // fluid 2 of the benchmark
{
    transportModel  Newtonian;
    nu              0.01;       // mu2 / rho2 = 1 / 100
    rho             100;
}

liquid                  // fluid 1
{
    transportModel  Newtonian;
    nu              0.01;       // mu1 / rho1 = 10 / 1000
    rho             1000;
}

sigma           24.5;
'''

SCHEMES = '''ddtSchemes      { default Euler; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    div(rhoPhi,U)    Gauss linearUpwind grad(U);
    div(phi,alpha)   Gauss vanLeer;
    div(phirb,alpha) Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    "alpha.bubble.*"
    {
        nAlphaCorr      2;
        nAlphaSubCycles 1;
        cAlpha          1;
        MULESCorr       yes;
        nLimiterIter    5;
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-8;
        relTol          0;
    }
    "pcorr.*"   { solver GAMG; smoother DIC; tolerance 1e-8; relTol 0; }
    p_rgh       { solver GAMG; smoother DIC; tolerance 1e-8; relTol 0.01; }
    p_rghFinal  { $p_rgh; relTol 0; }
    "U.*"       { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0; }
}

PIMPLE
{
    momentumPredictor   yes;
    nOuterCorrectors    1;
    nCorrectors         3;
    nNonOrthogonalCorrectors 0;
    pRefPoint           (0.5 1.95 0.005);   // closed box: fix the pressure level at one point
    pRefValue           0;
}

relaxationFactors { equations { ".*" 1; } }
'''

CONTROL = '''application     interFoam;

startFrom       latestTime;
startTime       0;
stopAt          endTime;
endTime         3;
deltaT          1e-4;
writeControl    adjustable;
writeInterval   0.02;           // alpha written every 0.02 for the circularity
purgeWrite      0;
writeFormat     binary;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  yes;
maxCo           0.2;
maxAlphaCo      0.2;
maxDeltaT       0.002;      // N = 1; tools/run_l5p02.sh sets 0.002 / N (capillary time-step limit)

functions
{
    ay   { type exprField; libs (fieldFunctionObjects); field ay; action new; autowrite false; executeControl timeStep; executeInterval 1; writeControl writeTime; expression "alpha.bubble*pos().y()"; }
    av   { type exprField; libs (fieldFunctionObjects); field av; action new; autowrite false; executeControl timeStep; executeInterval 1; writeControl writeTime; expression "alpha.bubble*U.y()"; }
    bubble
    {
        type            volFieldValue;
        libs            (fieldFunctionObjects);
        writeFields     false;
        log             false;
        regionType      all;
        operation       volIntegrate;
        fields          (alpha.bubble ay av);   // area, int(alpha y), int(alpha v); y_c and v_c = ratios
    }
}
'''

ALLRUN = '''#!/bin/sh
# L5-P02 rising bubble, OpenFOAM ESI: blockMesh, setAlphaField (exact volume fractions), interFoam to t = 3.
cd "${0%/*}" || exit 1
if [ ! -d constant/polyMesh ]; then
    blockMesh > log.blockMesh 2>&1
    checkMesh > log.checkMesh 2>&1
    setAlphaField > log.setAlphaField 2>&1
fi
interFoam >> log.solver 2>&1
touch case.foam
echo "area, int(alpha y), int(alpha v): postProcessing/bubble/0/volFieldValue.dat; circularity: tools/plot_l5p02.py"
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type noSlip;', 'type noSlip;', 'type slip;') + END)
    ffp = 'type fixedFluxPressure; value uniform 0;'
    write(f'{d}/0/p_rgh', h('volScalarField', '0', 'p_rgh') + fld('[1 -1 -2 0 0 0 0]', '0', ffp, ffp, ffp) + END)
    zg = 'type zeroGradient;'
    write(f'{d}/0/alpha.bubble', h('volScalarField', '0', 'alpha.bubble') + fld('[0 0 0 0 0 0 0]', '0', zg, zg, zg) + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + TRANSPORT + END)
    write(f'{d}/constant/g', h('uniformDimensionedVectorField', 'constant', 'g') + 'dimensions      [0 1 -2 0 0 0 0];\nvalue           (0 -0.98 0);\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/setAlphaFieldDict', h('dictionary', 'system', 'setAlphaFieldDict') +
          'field     "alpha.bubble";\ntype      cylinder;\ndirection (0 0 1);\nradius    0.25;\norigin    (0.5 0.5 0);\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* 0.[0-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L5-P02 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
