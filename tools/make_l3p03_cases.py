#!/usr/bin/env python3
"""Write the L3-P03 OpenFOAM case: balanced counterflow heat exchanger, two plug-flow water channels (slip walls, frozen
uniform velocity) separated by a steel wall, solved with chtMultiRegionSimpleFoam (regions fluidA, solid, fluidB).
Reference: exact fully developed relations in tools/l3p03_exact.py. Mesh factor N (cells 100N x (10N+4N+10N)) is set by
tools/run_l3p03.sh.
Usage (repository root): python tools/make_l3p03_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L3-P03/openfoam-esi/counterflow')
TITLE = 'Counterflow heat exchanger (conjugate heat transfer) - CFD Learning (MWI), L3-P03'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 1;

// x along the exchanger (L = 1 m), y across: fluidA 0..0.01, solid wall 0.01..0.012, fluidB 0.012..0.022
vertices
(
    (0 0 0)     (1 0 0)     (0 0.01 0)     (1 0.01 0)     (0 0.012 0)     (1 0.012 0)     (0 0.022 0)     (1 0.022 0)
    (0 0 0.01)  (1 0 0.01)  (0 0.01 0.01)  (1 0.01 0.01)  (0 0.012 0.01)  (1 0.012 0.01)  (0 0.022 0.01)  (1 0.022 0.01)
);

blocks          // tools/run_l3p03.sh scales the cell counts (N = 1: 100 x 10, 100 x 4, 100 x 10)
(
    hex (0 1 3 2 8 9 11 10)    fluidA (100 10 1) simpleGrading (1 1 1)
    hex (2 3 5 4 10 11 13 12)  solid  (100 4 1)  simpleGrading (1 1 1)
    hex (4 5 7 6 12 13 15 14)  fluidB (100 10 1) simpleGrading (1 1 1)
);

boundary
(
    inA       { type patch; faces ( (0 2 10 8) ); }      // hot water in at x = 0
    outA      { type patch; faces ( (1 3 11 9) ); }
    inB       { type patch; faces ( (5 7 15 13) ); }     // cold water in at x = L
    outB      { type patch; faces ( (4 6 14 12) ); }
    wallA     { type wall;  faces ( (0 1 9 8) ); }       // outer walls, adiabatic
    wallB     { type wall;  faces ( (6 7 15 14) ); }
    solidEnds { type wall;  faces ( (2 4 12 10) (3 5 13 11) ); }   // x = 0 and x = L ends of the wall, adiabatic
);

defaultPatch { name frontAndBack; type empty; }
'''

FLUID_THERMO = '''thermoType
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
    thermodynamics  { Cp 4000; Hf 0; }
    transport       { mu 1e-3; Pr 6.666666666667; }    // k = mu Cp / Pr = 0.6 W/(m K)
}
'''

SOLID_THERMO = '''thermoType
{
    type            heSolidThermo;
    mixture         pureMixture;
    transport       constIso;
    thermo          hConst;
    equationOfState rhoConst;
    specie          specie;
    energy          sensibleEnthalpy;
}

mixture
{
    specie          { molWeight 50; }
    transport       { kappa 15; }                      // stainless steel
    thermodynamics  { Hf 0; Cp 500; }
    equationOfState { rho 8000; }
}
'''

FLUID_SCHEMES = '''ddtSchemes      { default steadyState; }

gradSchemes     { default Gauss linear; }

divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss upwind;
    div(phi,h)      bounded Gauss linearUpwind grad(h);
    div(phi,K)      bounded Gauss linear;
    div(phi,Ekp)    bounded Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}

laplacianSchemes { default Gauss linear corrected; }

interpolationSchemes { default linear; }

snGradSchemes   { default corrected; }
'''

SOLID_SCHEMES = '''ddtSchemes      { default steadyState; }

gradSchemes     { default Gauss linear; }

divSchemes      { default none; }

laplacianSchemes { default Gauss linear corrected; }

interpolationSchemes { default linear; }

snGradSchemes   { default corrected; }
'''

FLUID_SOLUTION = '''solvers
{
    "(p_rgh|p_rghFinal)"
    {
        solver          GAMG;
        smoother        GaussSeidel;
        tolerance       1e-8;
        relTol          0.01;
    }
    "(U|h)"
    {
        solver          PBiCGStab;
        preconditioner  DILU;
        tolerance       1e-12;
        relTol          0.01;
    }
}

SIMPLE
{
    frozenFlow      yes;        // plug flow: the uniform velocity is kept, only the energy equation is solved
    momentumPredictor no;
    nNonOrthogonalCorrectors 0;
    pRefCell        0;
    pRefValue       1e5;
}

relaxationFactors
{
    equations { h 1; }
}
'''

SOLID_SOLUTION = '''solvers
{
    h
    {
        solver          PCG;
        preconditioner  DIC;
        tolerance       1e-12;
        relTol          0.01;
    }
}

SIMPLE
{
    nNonOrthogonalCorrectors 0;
}

relaxationFactors
{
    equations { h 1; }
}
'''

CONTROL = '''application     chtMultiRegionSimpleFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         1000;           // iterations; tools/run_l3p03.sh uses 1000 N
deltaT          1;

writeControl    timeStep;
writeInterval   1000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''

LAM = 'simulationType  laminar;\n'
RAD = 'radiation       off;\n\nradiationModel  none;\n'
REGIONS = 'regions\n(\n    fluid       (fluidA fluidB)\n    solid       (solid)\n);\n'
G = 'dimensions      [0 1 -2 0 0 0 0];\n\nvalue           (0 0 0);\n'

COUPLE_F = 'type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod fluidThermo; value uniform 325;'
COUPLE_S = 'type compressible::turbulentTemperatureCoupledBaffleMixed; Tnbr T; kappaMethod solidThermo; value uniform 325;'


def fluid_fields(tag, Tin, ux):
    """tag A or B. A enters at x = 0 (inA) moving +x; B enters at x = L (inB) moving -x."""
    other = 'fluidA_to_solid' if tag == 'A' else 'fluidB_to_solid'
    T = f'''dimensions      [0 0 0 1 0 0 0];

internalField   uniform 325;

boundaryField
{{
    in{tag}           {{ type fixedValue; value uniform {Tin}; }}
    out{tag}          {{ type zeroGradient; }}
    wall{tag}         {{ type zeroGradient; }}
    {other} {{ {COUPLE_F} }}
    frontAndBack  {{ type empty; }}
}}
'''
    U = f'''dimensions      [0 1 -1 0 0 0 0];

internalField   uniform ({ux} 0 0);

boundaryField
{{
    in{tag}           {{ type fixedValue; value uniform ({ux} 0 0); }}
    out{tag}          {{ type zeroGradient; }}
    wall{tag}         {{ type slip; }}
    {other} {{ type slip; }}
    frontAndBack  {{ type empty; }}
}}
'''
    p = '''dimensions      [1 -1 -2 0 0 0 0];

internalField   uniform 1e5;

boundaryField
{
    ".*"          { type calculated; value uniform 1e5; }
    frontAndBack  { type empty; }
}
'''
    prgh = f'''dimensions      [1 -1 -2 0 0 0 0];

internalField   uniform 1e5;

boundaryField
{{
    out{tag}          {{ type fixedValue; value uniform 1e5; }}
    ".*"          {{ type zeroGradient; }}
    frontAndBack  {{ type empty; }}
}}
'''
    return dict(T=T, U=U, p=p, p_rgh=prgh)


def solid_fields():
    T = f'''dimensions      [0 0 0 1 0 0 0];

internalField   uniform 325;

boundaryField
{{
    solidEnds        {{ type zeroGradient; }}
    "solid_to_.*"    {{ {COUPLE_S} }}
    frontAndBack     {{ type empty; }}
}}
'''
    p = '''dimensions      [1 -1 -2 0 0 0 0];

internalField   uniform 1e5;

boundaryField
{
    ".*"          { type calculated; value uniform 1e5; }
    frontAndBack  { type empty; }
}
'''
    return dict(T=T, p=p)


ALLRUN = '''#!/bin/sh
cd "${0%/*}" || exit
. ${WM_PROJECT_DIR:?}/bin/tools/RunFunctions
runApplication blockMesh
runApplication checkMesh
runApplication splitMeshRegions -cellZonesOnly -overwrite
rm -rf 0 && cp -r 0.orig 0
runApplication chtMultiRegionSimpleFoam
mv log.chtMultiRegionSimpleFoam log.solver
'''

README = '''L3-P03 counterflow heat exchanger (conjugate heat transfer), OpenFOAM ESI v2412.
Regions: fluidA (hot water in at x = 0, 350 K), solid (steel wall), fluidB (cold water in at x = 1 m, 300 K).
Plug flow (slip walls, frozenFlow yes): only energy is solved. Run ./Allrun; tools/run_l3p03.sh runs the mesh study.
'''


def main():
    w = lambda rel, cls, obj, body: write(os.path.join(OUT, rel), h(cls, os.path.dirname(rel) or '.', obj) + body + END)
    w('system/blockMeshDict', 'dictionary', 'blockMeshDict', BM)
    w('system/controlDict', 'dictionary', 'controlDict', CONTROL)
    w('system/fvSchemes', 'dictionary', 'fvSchemes', SOLID_SCHEMES)
    w('system/fvSolution', 'dictionary', 'fvSolution', '')
    w('constant/regionProperties', 'dictionary', 'regionProperties', REGIONS)
    w('constant/g', 'uniformDimensionedVectorField', 'g', G)
    for r in ('fluidA', 'fluidB'):
        w(f'system/{r}/fvSchemes', 'dictionary', 'fvSchemes', FLUID_SCHEMES)
        w(f'system/{r}/fvSolution', 'dictionary', 'fvSolution', FLUID_SOLUTION)
        w(f'constant/{r}/thermophysicalProperties', 'dictionary', 'thermophysicalProperties', FLUID_THERMO)
        w(f'constant/{r}/turbulenceProperties', 'dictionary', 'turbulenceProperties', LAM)
        w(f'constant/{r}/radiationProperties', 'dictionary', 'radiationProperties', RAD)
        w(f'constant/{r}/g', 'uniformDimensionedVectorField', 'g', G)
    w('system/solid/fvSchemes', 'dictionary', 'fvSchemes', SOLID_SCHEMES)
    w('system/solid/fvSolution', 'dictionary', 'fvSolution', SOLID_SOLUTION)
    w('constant/solid/thermophysicalProperties', 'dictionary', 'thermophysicalProperties', SOLID_THERMO)
    w('constant/solid/radiationProperties', 'dictionary', 'radiationProperties', RAD)
    cls = dict(T='volScalarField', U='volVectorField', p='volScalarField', p_rgh='volScalarField')
    for tag, Tin, ux in (('A', 350, 0.001), ('B', 300, -0.001)):
        for name, body in fluid_fields(tag, Tin, ux).items():
            w(f'0.orig/fluid{tag}/{name}', cls[name], name, body)
    for name, body in solid_fields().items():
        w(f'0.orig/solid/{name}', cls[name], name, body)
    write(os.path.join(OUT, 'Allrun'), ALLRUN)
    os.chmod(os.path.join(OUT, 'Allrun'), 0o755)
    write(os.path.join(OUT, 'README.txt'), README)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
