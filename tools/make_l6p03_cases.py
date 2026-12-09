#!/usr/bin/env python3
"""Write the L6-P03 OpenFOAM case: laminar plane jet (Bickley similarity solution, K = 1, nu = 0.01) carrying two
passive scalars, Sc = 1 and Sc = 2. Half domain (symmetry plane on the jet axis), x from 10 to 70 measured from the
virtual origin, y from 0 to 20. The inlet plane x = 10 gets the exact u, v and scalar profiles (setInlet.py writes them
on the patch faces); downstream simpleFoam with two scalarTransport function objects should stay on the exact solution.
Open (total-pressure) boundaries at the top and the outlet. Reference: tools/l6p03_exact.py.
Mesh factor N (120 N x 40 N cells) set by tools/run_l6p03.sh.
Usage (repository root): python tools/make_l6p03_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L6-P03/openfoam-esi/planeJet')
TITLE = 'Laminar plane jet mixing (Bickley jet, two scalars) - CFD Learning (MWI), L6-P03'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 1;

// x along the jet, measured from its virtual origin (inlet plane at x = 10); y across, symmetry plane on the axis
vertices ( (10 0 0) (70 0 0) (70 20 0) (10 20 0) (10 0 1) (70 0 1) (70 20 1) (10 20 1) );

blocks ( hex (0 1 2 3 4 5 6 7) (120 40 1) simpleGrading (1 20 1) );   // tools/run_l6p03.sh scales the cell counts

boundary
(
    inlet  { type patch; faces ( (0 4 7 3) ); }
    outlet { type patch; faces ( (1 2 6 5) ); }
    top    { type patch; faces ( (3 7 6 2) ); }
    axis   { type symmetryPlane; faces ( (0 1 5 4) ); }
);

defaultPatch { name frontAndBack; type empty; }
'''


def field(dims, internal, inlet, top, outlet):
    return f'''dimensions      {dims};

internalField   {internal};

boundaryField
{{
    inlet        {{ {inlet} }}     // setInlet.py replaces the value by the exact profile
    top          {{ {top} }}
    outlet       {{ {outlet} }}
    axis         {{ type symmetryPlane; }}
    frontAndBack {{ type empty; }}
}}
'''


OPEN_S = 'type inletOutlet; inletValue uniform 0; value uniform 0;'
FIELDS = {
    'U': ('volVectorField', field('[0 1 -1 0 0 0 0]', 'uniform (0 0 0)', 'type fixedValue; value uniform (0 0 0);',
                                  'type pressureInletOutletVelocity; value uniform (0 0 0);', 'type pressureInletOutletVelocity; value uniform (0 0 0);')),
    'p': ('volScalarField', field('[0 2 -2 0 0 0 0]', 'uniform 0', 'type zeroGradient;',
                                  'type totalPressure; p0 uniform 0; value uniform 0;', 'type totalPressure; p0 uniform 0; value uniform 0;')),
    's1': ('volScalarField', field('[0 0 0 0 0 0 0]', 'uniform 0', 'type fixedValue; value uniform 0;', OPEN_S, OPEN_S)),
    's2': ('volScalarField', field('[0 0 0 0 0 0 0]', 'uniform 0', 'type fixedValue; value uniform 0;', OPEN_S, OPEN_S)),
}

SET_INLET = '''#!/usr/bin/env python3
"""Write the exact Bickley-jet profiles (u, v, scalars with Sc = 1 and 2) on the inlet faces of 0/U, 0/s1, 0/s2.
Needs 0/C (postProcess -func writeCellCentres -time 0). K = Q = 1, nu = 0.01, inlet at x = 10 from the virtual origin."""
import math, re
K, Q, nu = 1.0, 1.0, 0.01
B = (K / (48 * nu**2))**(1 / 3)
A = (3 * K**2 / (32 * nu))**(1 / 3) / B
I = lambda m: math.sqrt(math.pi) * math.gamma(m / 2) / math.gamma((m + 1) / 2)

s = open('0/C').read()
blk = s[s.index('inlet', s.index('boundaryField')):]
m = re.search(r'value\\s+nonuniform\\s+List<vector>\\s*(\\d+)\\s*\\(', blk)
n = int(m.group(1))
pts = [tuple(float(t) for t in q.split()) for q in re.findall(r'\\(([^()]+)\\)', blk[m.end():])[:n]]
U, S1, S2 = [], [], []
for x, y, z in pts:
    e = B * y / x**(2 / 3)
    U.append((A * B * x**(-1 / 3) / math.cosh(e)**2, A / 3 * x**(-2 / 3) * (2 * e / math.cosh(e)**2 - math.tanh(e)), 0.0))
    S1.append(Q / (A * I(4)) * x**(-1 / 3) / math.cosh(e)**2)
    S2.append(Q / (A * I(6)) * x**(-1 / 3) / math.cosh(e)**4)


def put(path, values, vec):
    t = open(path).read()
    lst = '\\n'.join('(%.12g %.12g %.12g)' % v if vec else '%.12g' % v for v in values)
    new = 'value nonuniform List<%s> %d\\n(\\n%s\\n);' % ('vector' if vec else 'scalar', len(values), lst)
    old = 'value uniform (0 0 0);' if vec else 'value uniform 0;'
    i = t.index('inlet', t.index('boundaryField'))
    j = t.index(old, i)
    open(path, 'w').write(t[:j] + new + t[j + len(old):])


put('0/U', U, True); put('0/s1', S1, False); put('0/s2', S2, False)
print('inlet profiles written on', n, 'faces')
'''

TRANSPORT = 'transportModel  Newtonian;\n\nnu              0.01;\n'
TURB = 'simulationType  laminar;\n'

SCHEMES = '''ddtSchemes      { default steadyState; }

gradSchemes     { default Gauss linear; }

divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,s1)     bounded Gauss linearUpwind grad(s1);
    div(phi,s2)     bounded Gauss linearUpwind grad(s2);
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}

laplacianSchemes { default Gauss linear corrected; }

interpolationSchemes { default linear; }

snGradSchemes   { default corrected; }
'''

SOLUTION = '''solvers
{
    p
    {
        solver          GAMG;
        smoother        GaussSeidel;
        tolerance       1e-10;
        relTol          0.05;
    }
    "(U|s1|s2)"
    {
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-12;
        relTol          0.05;
    }
}

SIMPLE
{
    consistent      yes;
    nNonOrthogonalCorrectors 0;
    residualControl { p 1e-8; U 1e-9; }
}

relaxationFactors
{
    fields          { p 1; }
    equations       { ".*" 0.9; }
}
'''

CONTROL = '''application     simpleFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         20000;      // stops earlier when the residual controls are met
deltaT          1;

writeControl    timeStep;
writeInterval   20000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

functions
{
    s1                  // passive scalar, Sc = 1
    {
        type            scalarTransport;
        libs            (solverFunctionObjects);
        field           s1;
        D               0.01;
        resetOnStartUp  false;
        writeControl    writeTime;      // otherwise the field is written every iteration
    }
    s2                  // passive scalar, Sc = 2
    {
        $s1;
        field           s2;
        D               0.005;
    }
}
'''

ALLRUN = '''#!/bin/sh
cd "${0%/*}" || exit
. ${WM_PROJECT_DIR:?}/bin/tools/RunFunctions
rm -rf 0 && cp -r 0.orig 0
runApplication blockMesh
runApplication checkMesh
runApplication postProcess -func writeCellCentres -time 0
python3 setInlet.py > log.setInlet
runApplication simpleFoam
mv log.simpleFoam log.solver
'''


def main():
    w = lambda rel, cls, obj, body: write(os.path.join(OUT, rel), h(cls, os.path.dirname(rel) or '.', obj) + body + END)
    w('system/blockMeshDict', 'dictionary', 'blockMeshDict', BM)
    w('system/controlDict', 'dictionary', 'controlDict', CONTROL)
    w('system/fvSchemes', 'dictionary', 'fvSchemes', SCHEMES)
    w('system/fvSolution', 'dictionary', 'fvSolution', SOLUTION)
    w('constant/transportProperties', 'dictionary', 'transportProperties', TRANSPORT)
    w('constant/turbulenceProperties', 'dictionary', 'turbulenceProperties', TURB)
    for name, (cls, body) in FIELDS.items():
        w(f'0.orig/{name}', cls, name, body)
    write(os.path.join(OUT, 'setInlet.py'), SET_INLET)
    write(os.path.join(OUT, 'Allrun'), ALLRUN); os.chmod(os.path.join(OUT, 'Allrun'), 0o755)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
