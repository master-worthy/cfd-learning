#!/usr/bin/env python3
"""Write the L3-P01 OpenFOAM cases: laminar heated pipe (thermal entry, Graetz problem) on a 5-degree axisymmetric wedge.

The velocity is the fully developed Poiseuille profile u = 2 Ub (1 - (r/R)^2), set once with setExprFields and held fixed
(the flow part was checked in L1-P03); scalarTransportFoam then solves the steady energy equation u dT/dx = alpha lap(T).
D = 1 (R = 0.5), Ub = 1, alpha = 0.01 -> Pe_D = 100; pipe length 40 D (the constant-flux case needs about 0.3 D Pe to develop fully). Inlet T = 0.
  cwt  constant wall temperature, T_wall = 1
  chf  constant wall heat flux, dT/dr = 1 at the wall (q'' = k)
Usage (repository root): python tools/make_l3p01_cases.py
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L3-P01/openfoam-esi')
R, L, ALPHA = 0.5, 40.0, 0.01
A = math.radians(2.5); Z = R * math.tan(A)
NX, NY = 800, 20
TITLE = 'Laminar heated pipe (axisymmetric wedge) - CFD Learning (MWI), L3-P01'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = f'''scale 1;

// x = pipe axis, y = radius. Vertices 0 and 1 lie on the axis; 5-degree wedge, mid-plane radius exactly R = {R:g}.
vertices
(
    (0 0 0)  ({L:g} 0 0)
    ({L:g} {R:g} {-Z:.10f})  (0 {R:g} {-Z:.10f})
    ({L:g} {R:g} {Z:.10f})   (0 {R:g} {Z:.10f})
);

blocks   ( hex (0 1 2 3 0 1 4 5) ({NX} {NY} 1) simpleGrading (1 1 1) );

boundary
(
    inlet  {{ type patch; faces ( (0 3 5 0) ); }}
    outlet {{ type patch; faces ( (1 4 2 1) ); }}
    wall   {{ type wall;  faces ( (3 2 4 5) ); }}
    front  {{ type wedge; faces ( (0 1 2 3) ); }}
    back   {{ type wedge; faces ( (0 5 4 1) ); }}
);
'''


def fld(dims, init, inlet, outlet, wall):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    inlet  {{ {inlet} }}
    outlet {{ {outlet} }}
    wall   {{ {wall} }}
    front  {{ type wedge; }}
    back   {{ type wedge; }}
}}
'''


U = fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type fixedValue; value uniform (0 0 0);', 'type zeroGradient;', 'type noSlip;')
TWALL = {'cwt': 'type fixedValue; value uniform 1;', 'chf': 'type fixedGradient; gradient uniform 1;'}

SETEXPR = f'''// Poiseuille profile u = 2 Ub (1 - (r/R)^2), Ub = 1, R = {R:g}; r = y on the wedge mid-plane
expressions
(
    U
    {{
        field       U;
        dimensions  [0 1 -1 0 0 0 0];
        expression  #{{ vector(2*(1 - sqr(pos().y()/{R:g})), 0, 0) #}};
    }}
);
'''

SETEXPRB = f'''inletProfile
{{
    field   U;

    expressions
    (
        {{
            patch      inlet;
            target     value;
            expression #{{ vector(2*(1 - sqr(pos().y()/{R:g})), 0, 0) #}};
        }}
    );
}}
'''

SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes      { default none; div(phi,T) bounded Gauss linearUpwind grad(T); }
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
'''

SOLUTION = '''solvers
{
    T { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0; maxIter 5000; }
}

SIMPLE { nNonOrthogonalCorrectors 0; residualControl { T 1e-10; } }
'''

CONTROL = '''application     scalarTransportFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         500;    // steady iterations; linearUpwind is a deferred correction, so T needs a few dozen

deltaT          1;
writeControl    timeStep;
writeInterval   500;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''

ALLRUN = '''#!/bin/sh
# L3-P01 laminar heated pipe, OpenFOAM ESI: fixed Poiseuille velocity, steady scalar transport of T.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
setExprFields > log.setExprFields 2>&1
setExprBoundaryFields > log.setExprBoundaryFields 2>&1
scalarTransportFoam > log.solver 2>&1
postProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
echo "done: local Nu(x) with tools/plot_l3p01.py"
'''


def main():
    for case in ('cwt', 'chf'):
        d = os.path.join(OUT, case)
        write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
        write(f'{d}/0/U', h('volVectorField', '0', 'U') + U + END)
        write(f'{d}/0/T', h('volScalarField', '0', 'T') + fld('[0 0 0 1 0 0 0]', '0', 'type fixedValue; value uniform 0;', 'type zeroGradient;', TWALL[case]) + END)
        write(f'{d}/system/setExprFieldsDict', h('dictionary', 'system', 'setExprFieldsDict') + SETEXPR + END)
        write(f'{d}/system/setExprBoundaryFieldsDict', h('dictionary', 'system', 'setExprBoundaryFieldsDict') + SETEXPRB + END)
        write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
        write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
        write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
        write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') +
              f'DT              {ALPHA:g};   // thermal diffusivity alpha: Pe_D = Ub D / alpha = {1 / ALPHA:g}\n' + END)
        write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
        write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L3-P01 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
