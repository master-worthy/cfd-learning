#!/usr/bin/env python3
"""Write the L5-P01 OpenFOAM case: 2D collapse of a square water column (dam break), Martin & Moyce (1952) Part IV,
table 1 (n^2 = 1, a = 2 1/4 in = 0.05715 m). Water column a wide and a high in the corner of a tank 6a long and 2a high,
air above; interFoam (VOF). The surge-front position along the floor is extracted from the alpha fields written every
0.002 s by tools/plot_l5p01.py. Mesh factor N: 20N cells per a (tools/run_l5p01.sh).
Usage (repository root): python tools/make_l5p01_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L5-P01/openfoam-esi/damBreak')
TITLE = '2D dam break, square column (Martin & Moyce 1952, n2 = 1) - CFD Learning (MWI), L5-P01'
A = 0.05715


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = f'''scale {A};       // lengths below in units of the column width a = 2 1/4 in

vertices ( (0 0 0) (6 0 0) (6 2 0) (0 2 0) (0 0 0.1) (6 0 0.1) (6 2 0.1) (0 2 0.1) );

blocks ( hex (0 1 2 3 4 5 6 7) (120 40 1) simpleGrading (1 1 1) );   // 20 cells per a; tools/run_l5p01.sh multiplies by N

boundary
(
    floor      {{ type wall; faces ( (0 1 5 4) ); }}
    leftWall   {{ type wall; faces ( (0 4 7 3) ); }}    // the wall the column leans on (plane of symmetry in the experiment)
    rightWall  {{ type wall; faces ( (1 2 6 5) ); }}
    atmosphere {{ type patch; faces ( (3 7 6 2) ); }}
);

defaultPatch {{ name frontAndBack; type empty; }}
'''


def fld(dims, init, walls, atm):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    "(floor|leftWall|rightWall)" {{ {walls} }}
    atmosphere   {{ {atm} }}
    frontAndBack {{ type empty; }}
}}
'''


TRANSPORT = '''phases          (water air);

water { transportModel Newtonian; nu 1e-06;   rho 998.2; }
air   { transportModel Newtonian; nu 1.48e-05; rho 1; }

sigma           0.07;
'''

SETFIELDS = f'''defaultFieldValues ( volScalarFieldValue alpha.water 0 );

regions
(
    boxToCell
    {{
        box (-1 -1 -1) ({A} {A} 1);     // the column: 0 <= x <= a, 0 <= y <= a (cell faces lie on x = a and y = a)
        fieldValues ( volScalarFieldValue alpha.water 1 );
    }}
);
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
    "alpha.water.*"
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
    "pcorr.*"   { solver GAMG; smoother DIC; tolerance 1e-7; relTol 0; }
    p_rgh       { solver GAMG; smoother DIC; tolerance 1e-7; relTol 0.01; }
    p_rghFinal  { $p_rgh; relTol 0; }
    "U.*"       { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-7; relTol 0; }
}

PIMPLE
{
    momentumPredictor   no;
    nOuterCorrectors    1;
    nCorrectors         3;
    nNonOrthogonalCorrectors 0;
}

relaxationFactors { equations { ".*" 1; } }
'''

CONTROL = '''application     interFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         0.3;            // T = t sqrt(g/a) = 3.9: the front reaches about Z = 5.5
deltaT          1e-5;
writeControl    adjustable;
writeInterval   0.002;          // alpha written every 0.002 s for the front position
purgeWrite      0;
writeFormat     binary;
writePrecision  8;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  yes;
maxCo           0.25;
maxAlphaCo      0.25;
maxDeltaT       1e-3;
'''

ALLRUN = '''#!/bin/sh
# L5-P01 dam break, OpenFOAM ESI: blockMesh, setFields (water column), interFoam to t = 0.3 s.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
cp 0/alpha.water.orig 0/alpha.water
setFields > log.setFields 2>&1
interFoam > log.solver 2>&1
touch case.foam
echo "front position: tools/plot_l5p01.py (alpha.water along the floor in each written time)"
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type noSlip;', 'type pressureInletOutletVelocity; value uniform (0 0 0);') + END)
    write(f'{d}/0/p_rgh', h('volScalarField', '0', 'p_rgh') + fld('[1 -1 -2 0 0 0 0]', '0', 'type fixedFluxPressure; value uniform 0;', 'type totalPressure; p0 uniform 0;') + END)
    write(f'{d}/0/alpha.water.orig', h('volScalarField', '0', 'alpha.water') + fld('[0 0 0 0 0 0 0]', '0', 'type zeroGradient;', 'type inletOutlet; inletValue uniform 0; value uniform 0;') + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + TRANSPORT + END)
    write(f'{d}/constant/g', h('uniformDimensionedVectorField', 'constant', 'g') + 'dimensions      [0 1 -2 0 0 0 0];\nvalue           (0 -9.81 0);\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/setFieldsDict', h('dictionary', 'system', 'setFieldsDict') + SETFIELDS + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing 0.[0-9]* [1-9]* 0/alpha.water log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L5-P01 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
