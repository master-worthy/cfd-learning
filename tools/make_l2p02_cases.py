#!/usr/bin/env python3
"""Write the L2-P02 OpenFOAM cases: fully developed turbulent channel at Re_tau = 392.24 (Moser, Kim & Mansour DNS).

Units chosen so the DNS friction velocity is 1: half-height h = 1 m, nu = 1/392.24 m2/s, bulk velocity Ub = 17.5448 m/s
(the DNS bulk velocity in wall units, integrated from chan395.means). The model then predicts u_tau; the DNS answer is 1.
Domain: half channel 0 <= y <= h (symmetry at y = h), one cell long in x with cyclic ends, meanVelocityForce holds Ub.
  sst  k-omega SST, wall-resolved, graded mesh (first cell y+ < 1)
  kepsWF  standard k-epsilon with wall functions, uniform 6 cells (first cell centre y+ about 33)
Usage (repository root): python tools/make_l2p02_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L2-P02')
RETAU, UB = 392.24, 17.5448
NU = 1 / RETAU
TITLE = 'Turbulent channel Re_tau = 395 (Moser, Kim & Mansour) - CFD Learning (MWI), L2-P02'
K0 = 1.5 * (0.05 * UB) ** 2                      # 5 % intensity
L0 = 0.07                                        # mixing length ~ 0.07 h
EPS0 = 0.09 ** 0.75 * K0 ** 1.5 / L0
OM0 = K0 ** 0.5 / (0.09 ** 0.25 * L0)
CASES = {'sst': dict(model='kOmegaSST', ny=80, grade=60.0), 'kepsWF': dict(model='kEpsilon', ny=6, grade=1.0)}


def h(fl, cls, loc, obj):
    return head(fl, cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


def block_mesh(c, fl):
    return f'''{'scale' if fl == 'esi' else 'convertToMeters'} 1;

// half channel: wall at y = 0, symmetry plane at y = h = 1; one cell in x (cyclic), one in z (empty)
vertices ( (0 0 0) (0.1 0 0) (0.1 1 0) (0 1 0)  (0 0 0.1) (0.1 0 0.1) (0.1 1 0.1) (0 1 0.1) );

blocks   ( hex (0 1 2 3 4 5 6 7) (1 {c['ny']} 1) simpleGrading (1 {c['grade']:g} 1) );   // last/first cell height = {c['grade']:g}

boundary
(
    left         {{ type cyclic; neighbourPatch right; faces ( (0 4 7 3) ); }}
    right        {{ type cyclic; neighbourPatch left;  faces ( (1 2 6 5) ); }}
    bottom       {{ type wall;          faces ( (1 5 4 0) ); }}
    top          {{ type symmetryPlane; faces ( (3 7 6 2) ); }}
    frontAndBack {{ type empty;         faces ( (0 3 2 1) (4 5 6 7) ); }}
);
'''


def field(name, cls, dims, init, wall):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    left         {{ type cyclic; }}
    right        {{ type cyclic; }}
    bottom       {{ {wall} }}
    top          {{ type symmetryPlane; }}
    frontAndBack {{ type empty; }}
}}
'''


def fields(c):
    wf = c['model'] == 'kEpsilon'
    out = {
        'U': ('volVectorField', field('U', 'volVectorField', '[0 1 -1 0 0 0 0]', f'({UB} 0 0)', 'type noSlip;')),
        'p': ('volScalarField', field('p', 'volScalarField', '[0 2 -2 0 0 0 0]', '0', 'type zeroGradient;')),
        'k': ('volScalarField', field('k', 'volScalarField', '[0 2 -2 0 0 0 0]', f'{K0:.6g}',
                                      f'type kqRWallFunction; value uniform {K0:.6g};' if wf else 'type fixedValue; value uniform 1e-12;')),
        'nut': ('volScalarField', field('nut', 'volScalarField', '[0 2 -1 0 0 0 0]', '0',
                                        'type nutkWallFunction; value uniform 0;' if wf else 'type nutLowReWallFunction; value uniform 0;')),
    }
    if wf:
        out['epsilon'] = ('volScalarField', field('epsilon', 'volScalarField', '[0 2 -3 0 0 0 0]', f'{EPS0:.6g}', f'type epsilonWallFunction; value uniform {EPS0:.6g};'))
    else:
        out['omega'] = ('volScalarField', field('omega', 'volScalarField', '[0 0 -1 0 0 0 0]', f'{OM0:.6g}', f'type omegaWallFunction; value uniform {OM0:.6g};'))
    return out


def fv_schemes(c):
    t = 'epsilon' if c['model'] == 'kEpsilon' else 'omega'
    return f'''ddtSchemes      {{ default steadyState; }}
gradSchemes     {{ default Gauss linear; }}
divSchemes
{{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,k)      bounded Gauss limitedLinear 1;
    div(phi,{t})  bounded Gauss limitedLinear 1;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}}
laplacianSchemes     {{ default Gauss linear corrected; }}
interpolationSchemes {{ default linear; }}
snGradSchemes        {{ default corrected; }}
wallDist             {{ method meshWave; }}
'''


def fv_solution(c, fl):
    t = 'epsilon' if c['model'] == 'kEpsilon' else 'omega'
    pcorr = '    pcorr { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }\n' if fl == 'foundation' else ''
    return f'''solvers
{{
    p {{ solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0.05; }}
{pcorr}    "(U|k|{t})" {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-12; relTol 0.1; }}
}}

SIMPLE
{{
    consistent      yes;
    nNonOrthogonalCorrectors 0;
    pRefCell        0;
    pRefValue       0;
    // No residualControl: p and Uy are zero in a periodic channel, their scaled residuals are noise.
    // Judge convergence on the printed pressure gradient (= u_tau^2 / h) and the k residual.
}}

relaxationFactors
{{
    equations {{ U 0.9; k 0.7; {t} 0.7; }}
}}
'''


def control(fl):
    app = 'application     simpleFoam;' if fl == 'esi' else 'solver          incompressibleFluid;'
    return f'''{app}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         6000;
deltaT          1;
writeControl    timeStep;
writeInterval   6000;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
'''


def allrun(fl):
    if fl == 'esi':
        body = ('simpleFoam > log.simpleFoam 2>&1\n'
                'simpleFoam -postProcess -func wallShearStress -latestTime > log.wallShearStress 2>&1\n'
                'postProcess -func writeCellCentres -latestTime > log.writeCellCentres 2>&1\n'
                'grep "pressure gradient =" log.simpleFoam | tail -1     # = u_tau^2 / h; the DNS gives 1')
    else:
        body = ('foamRun > log.foamRun 2>&1\n'
                'foamPostProcess -solver incompressibleFluid -func wallShearStress -latestTime > log.wallShearStress 2>&1\n'
                'foamPostProcess -func writeCellCentres -latestTime > log.writeCellCentres 2>&1')
    return f'''#!/bin/sh
# L2-P02 turbulent channel: OpenFOAM {"ESI" if fl == "esi" else "Foundation (v13/v14)"} syntax.
cd "${{0%/*}}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
{body}
touch case.foam
'''


def main():
    for fl in ('esi', 'foundation'):
        for name, c in CASES.items():
            d = os.path.join(OUT, f'openfoam-{fl}', name)
            write(f'{d}/system/blockMeshDict', h(fl, 'dictionary', 'system', 'blockMeshDict') + block_mesh(c, fl) + END)
            for f, (cls, txt) in fields(c).items():
                write(f'{d}/0/{f}', h(fl, cls, '0', f) + txt + END)
            write(f'{d}/system/fvSchemes', h(fl, 'dictionary', 'system', 'fvSchemes') + fv_schemes(c) + END)
            write(f'{d}/system/fvSolution', h(fl, 'dictionary', 'system', 'fvSolution') + fv_solution(c, fl) + END)
            write(f'{d}/system/controlDict', h(fl, 'dictionary', 'system', 'controlDict') + control(fl) + END)
            ras = f'simulationType  RAS;\n\nRAS\n{{\n    model           {c["model"]};\n    turbulence      on;\n    printCoeffs     on;\n}}\n'
            if fl == 'esi':
                write(f'{d}/constant/transportProperties', h(fl, 'dictionary', 'constant', 'transportProperties') + f'transportModel  Newtonian;\n\nnu              {NU:.8g};   // 1 / Re_tau\n' + END)
                write(f'{d}/constant/turbulenceProperties', h(fl, 'dictionary', 'constant', 'turbulenceProperties') + ras + END)
                write(f'{d}/system/fvOptions', h(fl, 'dictionary', 'system', 'fvOptions') +
                      f'momentumSource\n{{\n    type            meanVelocityForce;\n    selectionMode   all;\n    fields          (U);\n    Ubar            ({UB} 0 0);   // DNS bulk velocity in wall units\n}}\n' + END)
            else:
                write(f'{d}/constant/physicalProperties', h(fl, 'dictionary', 'constant', 'physicalProperties') + f'viscosityModel  constant;\n\nnu              {NU:.8g};\n' + END)
                write(f'{d}/constant/momentumTransport', h(fl, 'dictionary', 'constant', 'momentumTransport') + ras + END)
                write(f'{d}/system/fvConstraints', h(fl, 'dictionary', 'system', 'fvConstraints') +
                      f'meanVelocityForce\n{{\n    type            meanVelocityForce;\n    select          all;\n    Ubar            ({UB} 0 0);\n}}\n' + END)
            write(f'{d}/Allrun', allrun(fl)); os.chmod(f'{d}/Allrun', 0o755)
            write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L2-P02 (OpenFOAM)')


if __name__ == '__main__':
    main()
