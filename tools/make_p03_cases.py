#!/usr/bin/env python3
"""Write the L1-P03 OpenFOAM cases (laminar pipe, axisymmetric wedge) and Fluent axisymmetric meshes.

D = 1 m (R = 0.5 m), rho = 1, mu = 0.01, Ubar = 1 m/s, Re_D = 100.
  developing             L = 15 D pipe, uniform 1 m/s inlet, outlet p = 0, icoFoam run in time to steady state (reference case)
  developing-simpleFoam  the same pipe with simpleFoam: kept as a lesson, because on a wedge mesh it gives dp/dx about 25 % high
                         (observed with ESI v2412; icoFoam and a scalar laplacianFoam check on the same mesh are exact)
Wedge: 5 degrees total about the x-axis; outer vertices at y = R, z = +-R tan(2.5 deg), so the mid-plane radius is exactly R.
Usage (repository root): python tools/make_p03_cases.py
"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, FV_SCHEMES, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L1-P03')
R, A = 0.5, math.radians(2.5)
Z = R * math.tan(A)
CASES = {'developing': dict(L=15.0, nx=300, ny=20, periodic=False, ico=True),
         'developing-simpleFoam': dict(L=15.0, nx=300, ny=20, periodic=False, ico=False)}
TITLE = 'Laminar pipe flow (axisymmetric wedge) - CFD Learning (MWI), L1-P03'


def h(fl, cls, loc, obj):
    return head(fl, cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def block_mesh(c, fl):
    L = c['L']
    ends = ('    left  { type cyclic; neighbourPatch right; faces ( (0 3 5 0) ); }\n'
            '    right { type cyclic; neighbourPatch left;  faces ( (1 4 2 1) ); }' if c['periodic'] else
            '    inlet  { type patch; faces ( (0 3 5 0) ); }\n    outlet { type patch; faces ( (1 4 2 1) ); }')
    return f'''{'scale' if fl == 'esi' else 'convertToMeters'} 1;

// x = pipe axis, y = radius. Vertices 0 and 1 lie on the axis; the block is a hex with collapsed axis edge.
vertices
(
    (0 0 0)                 // 0  axis, inlet end
    ({L:g} 0 0)               // 1  axis, outlet end
    ({L:g} {R:g} {-Z:.10f})   // 2
    (0 {R:g} {-Z:.10f})       // 3
    ({L:g} {R:g} {Z:.10f})    // 4
    (0 {R:g} {Z:.10f})        // 5
);

blocks   ( hex (0 1 2 3 0 1 4 5) ({c['nx']} {c['ny']} 1) simpleGrading (1 1 1) );

boundary
(
{ends}
    wall  {{ type wall;  faces ( (3 2 4 5) ); }}
    front {{ type wedge; faces ( (0 1 2 3) ); }}
    back  {{ type wedge; faces ( (0 5 4 1) ); }}
);
'''


def field(c, kind):
    if kind == 'U':
        ends = ('    left  { type cyclic; }\n    right { type cyclic; }' if c['periodic'] else
                '    inlet  { type fixedValue; value uniform (1 0 0); }\n    outlet { type zeroGradient; }')
        return f'''dimensions      [0 1 -1 0 0 0 0];

internalField   uniform {'(1 0 0)' if c['periodic'] else '(0 0 0)'};

boundaryField
{{
{ends}
    wall  {{ type noSlip; }}
    front {{ type wedge; }}
    back  {{ type wedge; }}
}}
'''
    ends = ('    left  { type cyclic; }\n    right { type cyclic; }' if c['periodic'] else
            '    inlet  { type zeroGradient; }\n    outlet { type fixedValue; value uniform 0; }')
    return f'''dimensions      [0 2 -2 0 0 0 0];

internalField   uniform 0;

boundaryField
{{
{ends}
    wall  {{ type zeroGradient; }}
    front {{ type wedge; }}
    back  {{ type wedge; }}
}}
'''


FV_SCHEMES_ICO = FV_SCHEMES.replace('default steadyState;', 'default Euler;').replace('bounded Gauss linearUpwind grad(U)', 'Gauss linearUpwind grad(U)')


def fv_solution_ico(c, fl):
    pcorr = '    pcorr { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }\n' if fl == 'foundation' else ''
    algo = 'PISO' if fl == 'esi' else 'PIMPLE'
    return f'''solvers
{{
    p      {{ solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0.01; }}
    pFinal {{ $p; relTol 0; }}
{pcorr}    "U.*"  {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0; }}
}}

{algo}
{{
    nCorrectors     2;
    nNonOrthogonalCorrectors 0;
}}
'''


def control_ico(c, fl):
    app = 'application     icoFoam;' if fl == 'esi' else 'solver          incompressibleFluid;'
    dt = 0.25 * c['L'] / c['nx']        # Courant number about 0.5 at the centreline speed 2 m/s
    return f'''{app}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         40;        // s: about 2.7 flow-through times and 1.6 viscous times R^2/nu; steady by then
deltaT          {dt:g};    // Co ~ 0.5; scale with the cell size when you refine
writeControl    runTime;
writeInterval   40;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''


def fv_solution(c, fl):
    pcorr = '    pcorr { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }\n' if fl == 'foundation' else ''
    ctrl = ('    pRefCell        0;        // no boundary fixes p: pin the level\n    pRefValue       0;\n'
            '    // No residualControl: p and Uy are zero here, so their scaled residuals are round-off noise.\n'
            '    // The run stops at endTime; check that the Ux residual and dp/dx have levelled off.\n'
            if c['periodic'] else '    residualControl { p 1e-7; }   // U left out: Uz is zero on a wedge, its scaled residual is round-off noise\n')
    return f'''solvers
{{
    p {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.05; }}
{pcorr}    U {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }}
}}

SIMPLE
{{
    consistent      yes;      // SIMPLEC
    nNonOrthogonalCorrectors 0;
{ctrl}}}

relaxationFactors {{ equations {{ U 0.9; }} }}
'''


def control(c, fl):
    app = 'application     simpleFoam;' if fl == 'esi' else 'solver          incompressibleFluid;'
    n = 3000 if c['periodic'] else 20000
    return f'''{app}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {n};
deltaT          1;
writeControl    timeStep;
writeInterval   {n};
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''


def xprof(c):
    return c['L'] / 2 if c['periodic'] else 12.0


def sample_lines(c):
    x = xprof(c)
    return f'''type                sets;
libs                (sampling);
interpolationScheme cellPoint;
setFormat           raw;
fields              (p U);

sets
{{
    profile     // u(r) on the wedge mid-plane at x = {x:g}
    {{
        type        uniform;
        axis        y;
        start       ({x:g} 0 0);
        end         ({x:g} {R:g} 0);
        nPoints     101;
    }}
    centreline  // u(x) along the axis (just off it, r = 1e-4 m)
    {{
        type        uniform;
        axis        x;
        start       (0 0.0001 0);
        end         ({c['L']:g} 0.0001 0);
        nPoints     {11 if c['periodic'] else 401};
    }}
}}
'''


def allrun(c, fl):
    x = xprof(c)
    if fl == 'esi':
        sol = 'icoFoam' if c['ico'] else 'simpleFoam'
        solve, log = f'{sol} > log.{sol} 2>&1', f'log.{sol}'
        post = ('postProcess -func sampleLines -latestTime > log.sample 2>&1\n'
                f'{"pimpleFoam" if c["ico"] else "simpleFoam"} -postProcess -func wallShearStress -latestTime > log.wallShearStress 2>&1')
    else:
        solve, log = 'foamRun > log.foamRun 2>&1', 'log.foamRun'
        post = (f'foamPostProcess -func "graphUniform(start=({x:g} 0 0), end=({x:g} {R:g} 0), nPoints=101, fields=(U))" -latestTime > log.graph 2>&1\n'
                'foamPostProcess -solver incompressibleFluid -func wallShearStress -latestTime > log.wallShearStress 2>&1')
    return f'''#!/bin/sh
# L1-P03: OpenFOAM {"ESI (openfoam.com)" if fl == "esi" else "Foundation (openfoam.org v13/v14)"} syntax.
cd "${{0%/*}}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
{solve}
{post}
touch case.foam
grep "converged in" {log} || echo "Ran to endTime - check {log}"
'''


def main():
    for fl in ('esi', 'foundation'):
        for name, c in CASES.items():
            d = os.path.join(OUT, f'openfoam-{fl}', name if fl == 'esi' else 'developing')
            if c['ico'] and fl == 'foundation':
                continue      # Foundation has no icoFoam; its incompressibleFluid module is the simpleFoam-type case below
            write(f'{d}/system/blockMeshDict', h(fl, 'dictionary', 'system', 'blockMeshDict') + block_mesh(c, fl) + END)
            write(f'{d}/0/U', h(fl, 'volVectorField', '0', 'U') + field(c, 'U') + END)
            write(f'{d}/0/p', h(fl, 'volScalarField', '0', 'p') + field(c, 'p') + END)
            if c['ico'] and fl == 'foundation':
                continue      # Foundation has no icoFoam; its incompressibleFluid module is the simpleFoam-type case below
            ico = c['ico']
            write(f'{d}/system/fvSchemes', h(fl, 'dictionary', 'system', 'fvSchemes') + (FV_SCHEMES_ICO if ico else FV_SCHEMES) + END)
            write(f'{d}/system/fvSolution', h(fl, 'dictionary', 'system', 'fvSolution') + (fv_solution_ico(c, fl) if ico else fv_solution(c, fl)) + END)
            write(f'{d}/system/controlDict', h(fl, 'dictionary', 'system', 'controlDict') + (control_ico(c, fl) if ico else control(c, fl)) + END)
            if fl == 'esi':
                write(f'{d}/system/sampleLines', h(fl, 'dictionary', 'system', 'sampleLines') + sample_lines(c) + END)
                write(f'{d}/constant/transportProperties', h(fl, 'dictionary', 'constant', 'transportProperties') + 'transportModel  Newtonian;   // icoFoam reads only nu; pimpleFoam -postProcess (wall shear) needs both\n\nnu              0.01;\n' + END)
                write(f'{d}/constant/turbulenceProperties', h(fl, 'dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
                if c['periodic']:
                    write(f'{d}/system/fvOptions', h(fl, 'dictionary', 'system', 'fvOptions') +
                          'momentumSource\n{\n    type            meanVelocityForce;\n    selectionMode   all;\n    fields          (U);\n    Ubar            (1 0 0);\n}\n' + END)
            else:
                write(f'{d}/constant/physicalProperties', h(fl, 'dictionary', 'constant', 'physicalProperties') + 'viscosityModel  constant;\n\nnu              0.01;\n' + END)
                write(f'{d}/constant/momentumTransport', h(fl, 'dictionary', 'constant', 'momentumTransport') + 'simulationType  laminar;\n' + END)
                if c['periodic']:
                    write(f'{d}/system/fvConstraints', h(fl, 'dictionary', 'system', 'fvConstraints') +
                          'meanVelocityForce\n{\n    type            meanVelocityForce;\n    select          all;       // v9 and older: selectionMode all;\n    Ubar            (1 0 0);\n}\n' + END)
            write(f'{d}/Allrun', allrun(c, fl)); os.chmod(f'{d}/Allrun', 0o755)
            write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    mdir = os.path.join(OUT, 'fluent-meshes'); os.makedirs(mdir, exist_ok=True)
    w = os.path.join(ROOT, 'tools/fluent_msh2d.py')
    for L, nx, ny, name in ((15, 150, 10, 'pipe_axisym_150x10.msh'), (15, 300, 20, 'pipe_axisym_300x20.msh')):
        subprocess.run([sys.executable, w, 'pipe', str(L), str(R), str(nx), str(ny), os.path.join(mdir, name)], check=True)
    print('wrote cases/L1-P03')


if __name__ == '__main__':
    main()
