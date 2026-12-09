#!/usr/bin/env python3
"""Write the L4-P03 OpenFOAM case: Mach 2 flow over a 10-degree ramp (2D wedge), rhoCentralFoam (ESI), inviscid.

Normalised gas: R = 1 J/(kg K) (molWeight 8314.47), Cp = 3.5 (gamma = 1.4); free stream p = 1, T = 1 (rho = 1),
c = sqrt(1.4) = 1.18322, U = 2 c = 2.36643 m/s. Domain: flat run-in -0.5 <= x <= 0 (symmetry), ramp 0 <= x <= 1.5 at 10 deg
(slip wall), top y = 1.5 (symmetry; the shock leaves through the outlet before reaching it), supersonic outlet.
Marched in time to a steady state (t = 6, about 7 flow-through times). Usage (repository root): python tools/make_l4p03_cases.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L4-P03/openfoam-esi/wedge')
TH = math.radians(10.0); XR, H, X0 = 1.5, 1.5, -0.5
YR = XR * math.tan(TH)
U1 = 2 * math.sqrt(1.4)
N = 1   # mesh factor: run-in 20N, ramp 60N, height 60N cells
TITLE = 'Supersonic wedge (oblique shock) - CFD Learning (MWI), L4-P03'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = f'''scale 1;

// 0-2: bottom line (run-in start, ramp start, ramp end); 3-5: top line; +6 for the back plane (z = 0.01)
vertices
(
    ({X0:g} 0 0) (0 0 0) ({XR:g} {YR:.10f} 0)  ({X0:g} {H:g} 0) (0 {H:g} 0) ({XR:g} {H:g} 0)
    ({X0:g} 0 0.01) (0 0 0.01) ({XR:g} {YR:.10f} 0.01)  ({X0:g} {H:g} 0.01) (0 {H:g} 0.01) ({XR:g} {H:g} 0.01)
);

nRunIn  20;
nRamp   60;
nHeight 60;

blocks
(
    hex (0 1 4 3 6 7 10 9)  ($nRunIn $nHeight 1) simpleGrading (1 1 1)
    hex (1 2 5 4 7 8 11 10) ($nRamp  $nHeight 1) simpleGrading (1 1 1)
);

boundary
(
    inlet        {{ type patch;         faces ( (0 6 9 3) ); }}
    outlet       {{ type patch;         faces ( (2 5 11 8) ); }}
    runIn        {{ type symmetryPlane; faces ( (0 1 7 6) ); }}
    ramp         {{ type wall;          faces ( (1 2 8 7) ); }}
    top          {{ type symmetryPlane; faces ( (3 9 10 4) (4 10 11 5) ); }}
    frontAndBack {{ type empty;         faces ( (0 3 4 1) (1 4 5 2) (6 7 10 9) (7 8 11 10) ); }}
);
'''


def fld(dims, init, inlet, ramp):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inlet        {{ {inlet} }}
    outlet       {{ type zeroGradient; }}     // supersonic outflow: everything leaves
    runIn        {{ type symmetryPlane; }}
    ramp         {{ {ramp} }}
    top          {{ type symmetryPlane; }}
    frontAndBack {{ type empty; }}
}}
'''


THERMO = '''thermoType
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
    specie         { molWeight 8314.47; }   // R = 1 J/(kg K) to 8 digits, so T = p / rho
    thermodynamics { Cp 3.5; Hf 0; }        // gamma = 1.4
    transport      { mu 0; Pr 1; }          // inviscid (Euler equations)
}
'''

SCHEMES = '''fluxScheme      Kurganov;

ddtSchemes      { default Euler; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(tauMC) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes
{
    default          linear;
    reconstruct(rho) vanLeer;
    reconstruct(U)   vanLeerV;
    reconstruct(T)   vanLeer;
}
snGradSchemes   { default corrected; }
'''

SOLUTION = '''solvers
{
    "(rho|rhoU|rhoE)" { solver diagonal; }
    U { solver smoothSolver; smoother GaussSeidel; nSweeps 2; tolerance 1e-09; relTol 0.01; }
    e { $U; tolerance 1e-10; relTol 0; }
}
'''

CONTROL = '''application     rhoCentralFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         6;
deltaT          1e-4;
writeControl    adjustable;
writeInterval   1;
purgeWrite      2;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  yes;
maxCo           0.2;
maxDeltaT       1;

functions
{
    rampPressure
    {
        type            surfaceFieldValue;
        libs            (fieldFunctionObjects);
        writeControl    timeStep;
        writeInterval   50;
        log             false;
        regionType      patch;
        name            ramp;
        operation       areaAverage;
        fields          (p);
        writeFields     false;
    }
}
'''

ALLRUN = '''#!/bin/sh
# L4-P03 Mach 2 flow over a 10-degree ramp, OpenFOAM ESI: rhoCentralFoam marched to a steady state.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
rhoCentralFoam > log.solver 2>&1
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
tail -1 postProcessing/rampPressure/0/surfaceFieldValue.dat   # mean ramp pressure: compare with p2/p1
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', f'({U1:.10f} 0 0)', f'type fixedValue; value uniform ({U1:.10f} 0 0);', 'type slip;') + END)
    write(f'{d}/0/p', h('volScalarField', '0', 'p') + fld('[1 -1 -2 0 0 0 0]', '1', 'type fixedValue; value uniform 1;', 'type zeroGradient;') + END)
    write(f'{d}/0/T', h('volScalarField', '0', 'T') + fld('[0 0 0 1 0 0 0]', '1', 'type fixedValue; value uniform 1;', 'type zeroGradient;') + END)
    write(f'{d}/constant/thermophysicalProperties', h('dictionary', 'constant', 'thermophysicalProperties') + THERMO + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* 0.[0-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L4-P03 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
