#!/usr/bin/env python3
"""Write the L3-P02 OpenFOAM cases: natural convection in a differentially heated square cavity (de Vahl Davis benchmark).

Non-dimensional set-up so that velocities come out in units of alpha/L (the benchmark's scaling):
  L = 1 m, Delta T = 1 K (hot wall x = 0 at T = 1, cold wall x = 1 at T = 0, top and bottom adiabatic),
  alpha = 1 m2/s, nu = Pr alpha = 0.71 m2/s, beta = 0.01 1/K, |g| = Ra nu alpha / (beta Delta T L^3).
One case per Ra = 1e3, 1e4, 1e5, 1e6 (only g changes). Solver: buoyantBoussinesqSimpleFoam (ESI), laminar.
Usage (repository root): python tools/make_l3p02_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L3-P02')
PR, ALPHA, BETA = 0.71, 1.0, 0.01
NU = PR * ALPHA
RAS = {'Ra1e3': 1e3, 'Ra1e4': 1e4, 'Ra1e5': 1e5, 'Ra1e6': 1e6}
N = 80
TITLE = 'Natural convection in a square cavity (de Vahl Davis) - CFD Learning (MWI), L3-P02'


def h(fl, cls, loc, obj):
    return head(fl, cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def bm(fl):
    return f'''{'scale' if fl == 'esi' else 'convertToMeters'} 1;

vertices ( (0 0 0) (1 0 0) (1 1 0) (0 1 0)  (0 0 0.1) (1 0 0.1) (1 1 0.1) (0 1 0.1) );

blocks   ( hex (0 1 2 3 4 5 6 7) ({N} {N} 1) simpleGrading (1 1 1) );

boundary
(
    hot          {{ type wall;  faces ( (0 4 7 3) ); }}    // x = 0, T = 1
    cold         {{ type wall;  faces ( (1 2 6 5) ); }}    // x = 1, T = 0
    adiabatic    {{ type wall;  faces ( (3 7 6 2) (1 5 4 0) ); }}
    frontAndBack {{ type empty; faces ( (0 3 2 1) (4 5 6 7) ); }}
);
'''


def fld(dims, init, hot, cold, adia):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    hot          {{ {hot} }}
    cold         {{ {cold} }}
    adiabatic    {{ {adia} }}
    frontAndBack {{ type empty; }}
}}
'''


FIELDS = {
    'U': ('volVectorField', fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type noSlip;', 'type noSlip;', 'type noSlip;')),
    'T': ('volScalarField', fld('[0 0 0 1 0 0 0]', '0.5', 'type fixedValue; value uniform 1;', 'type fixedValue; value uniform 0;', 'type zeroGradient;')),
    'p_rgh': ('volScalarField', fld('[0 2 -2 0 0 0 0]', '0', 'type fixedFluxPressure; value uniform 0;', 'type fixedFluxPressure; value uniform 0;', 'type fixedFluxPressure; value uniform 0;')),
    'p': ('volScalarField', fld('[0 2 -2 0 0 0 0]', '0', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;')),
    'alphat': ('volScalarField', fld('[0 2 -1 0 0 0 0]', '0', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;', 'type calculated; value uniform 0;')),
}

SCHEMES = '''ddtSchemes      { default steadyState; }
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
'''

SOLUTION = '''solvers
{
    p_rgh { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.05; }
    "(U|T)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }
}

SIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 0;
    pRefCell        0;
    pRefValue       0;
    residualControl { p_rgh 1e-6; U 1e-7; T 1e-7; }
}

relaxationFactors
{
    fields    { p_rgh 0.7; }
    equations { U 0.5; T 0.7; }
}
'''


def control(fl):
    app = 'application     buoyantBoussinesqSimpleFoam;' if fl == 'esi' else 'solver          incompressibleFluid;   // with buoyancy via the Boussinesq momentum source: see the Solution tab'
    return f'''{app}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         30000;
deltaT          1;
writeControl    timeStep;
writeInterval   30000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''


SAMPLE = '''type                sets;
libs                (sampling);
interpolationScheme cellPoint;
setFormat           raw;
fields              (U T);

sets
{
    vertical   { type uniform; axis y; start (0.5 0 0.05); end (0.5 1 0.05); nPoints 401; }   // u on x = 0.5
    horizontal { type uniform; axis x; start (0 0.5 0.05); end (1 0.5 0.05); nPoints 401; }   // v on y = 0.5
}
'''

ALLRUN = '''#!/bin/sh
# L3-P02 differentially heated cavity, OpenFOAM ESI. Nu = average of -dT/dx on the hot wall (L = 1, Delta T = 1).
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
buoyantBoussinesqSimpleFoam > log.solver 2>&1
postProcess -func sampleLines -latestTime > log.sample 2>&1
postProcess -func "grad(T)" -latestTime > log.gradT 2>&1
touch case.foam
grep "converged in" log.solver || echo "Not converged within endTime - check log.solver"
'''


def main():
    for name, ra in RAS.items():
        d = os.path.join(OUT, 'openfoam-esi', name); fl = 'esi'
        write(f'{d}/system/blockMeshDict', h(fl, 'dictionary', 'system', 'blockMeshDict') + bm(fl) + END)
        for f, (cls, txt) in FIELDS.items():
            write(f'{d}/0/{f}', h(fl, cls, '0', f) + txt + END)
        write(f'{d}/system/fvSchemes', h(fl, 'dictionary', 'system', 'fvSchemes') + SCHEMES + END)
        write(f'{d}/system/fvSolution', h(fl, 'dictionary', 'system', 'fvSolution') + SOLUTION + END)
        write(f'{d}/system/controlDict', h(fl, 'dictionary', 'system', 'controlDict') + control(fl) + END)
        write(f'{d}/system/sampleLines', h(fl, 'dictionary', 'system', 'sampleLines') + SAMPLE + END)
        g = ra * NU * ALPHA / BETA
        write(f'{d}/constant/g', h(fl, 'uniformDimensionedVectorField', 'constant', 'g') +
              f'dimensions      [0 1 -2 0 0 0 0];\nvalue           (0 {-g:.10g} 0);   // |g| = Ra nu alpha / (beta dT L^3), Ra = {ra:g}\n' + END)
        write(f'{d}/constant/transportProperties', h(fl, 'dictionary', 'constant', 'transportProperties') +
              f'transportModel  Newtonian;\n\nnu              {NU:g};      // Pr * alpha\nbeta            {BETA:g};     // 1/K\nTRef            0.5;      // K, mean of the wall temperatures\nPr              {PR:g};\nPrt             0.85;\n' + END)
        write(f'{d}/constant/turbulenceProperties', h(fl, 'dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
        write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
        write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L3-P02 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
