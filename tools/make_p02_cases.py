#!/usr/bin/env python3
"""Write the L1-P02 OpenFOAM cases (ESI and Foundation syntax) and Fluent meshes.

Cases (H = 1 m, rho = 1 kg/m3, mu = 0.01 kg/(m s), nu = 0.01 m2/s):
  poiseuille  periodic segment L = 1 m, mean velocity 1 m/s imposed by a momentum source (meanVelocityForce)
  couette     periodic segment L = 1 m, top wall moving at 1 m/s, no pressure gradient
  developing  L = 20 m channel, uniform inlet 1 m/s, outlet p = 0
Usage (repository root): python tools/make_p02_cases.py
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L1-P02')
HEAD = '''/*--------------------------------*- C++ -*----------------------------------*\\
  Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02
\\*---------------------------------------------------------------------------*/
FoamFile
{{
{ver}    format      ascii;
    class       {cls};
    location    "{loc}";
    object      {obj};
}}
// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

'''
END = '\n// ************************************************************************* //\n'

CASES = {
    'poiseuille': dict(L=1.0, nx=4, ny=20, periodic=True, lid=0.0, force=True),
    'couette': dict(L=1.0, nx=4, ny=20, periodic=True, lid=1.0, force=False),
    'developing': dict(L=20.0, nx=200, ny=20, periodic=False, lid=0.0, force=False),
}


def head(flavour, cls, loc, obj):
    return HEAD.format(ver='    version     2.0;\n' if flavour == 'esi' else '', cls=cls, loc=loc, obj=obj)


def block_mesh(c):
    L, nx, ny = c['L'], c['nx'], c['ny']
    if c['periodic']:
        ends = f'''    left  {{ type cyclic; neighbourPatch right; faces ( (0 4 7 3) ); }}
    right {{ type cyclic; neighbourPatch left;  faces ( (1 2 6 5) ); }}'''
    else:
        ends = '''    inlet  { type patch; faces ( (0 4 7 3) ); }
    outlet { type patch; faces ( (1 2 6 5) ); }'''
    return f'''{{scale}} 1;

vertices ( (0 0 0) ({L:g} 0 0) ({L:g} 1 0) (0 1 0)  (0 0 0.1) ({L:g} 0 0.1) ({L:g} 1 0.1) (0 1 0.1) );

blocks   ( hex (0 1 2 3 4 5 6 7) ({nx} {ny} 1) simpleGrading (1 1 1) );

boundary
(
{ends}
    top          {{ type wall;  faces ( (3 7 6 2) ); }}
    bottom       {{ type wall;  faces ( (1 5 4 0) ); }}
    frontAndBack {{ type empty; faces ( (0 3 2 1) (4 5 6 7) ); }}
);
'''


def field_U(c):
    ends = ('    left  { type cyclic; }\n    right { type cyclic; }' if c['periodic'] else
            '    inlet  { type fixedValue; value uniform (1 0 0); }\n    outlet { type zeroGradient; }')
    top = f'type fixedValue; value uniform ({c["lid"]:g} 0 0);' if c['lid'] else 'type noSlip;'
    init = '(1 0 0)' if c['force'] else '(0 0 0)'
    return f'''dimensions      [0 1 -1 0 0 0 0];

internalField   uniform {init};

boundaryField
{{
{ends}
    top          {{ {top} }}
    bottom       {{ type noSlip; }}
    frontAndBack {{ type empty; }}
}}
'''


def field_p(c):
    ends = ('    left  { type cyclic; }\n    right { type cyclic; }' if c['periodic'] else
            '    inlet  { type zeroGradient; }\n    outlet { type fixedValue; value uniform 0; }')
    return f'''dimensions      [0 2 -2 0 0 0 0];

internalField   uniform 0;

boundaryField
{{
{ends}
    top          {{ type zeroGradient; }}
    bottom       {{ type zeroGradient; }}
    frontAndBack {{ type empty; }}
}}
'''


FV_SCHEMES = '''ddtSchemes      { default steadyState; }
gradSchemes     { default Gauss linear; }
divSchemes
{
    default         none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
wallDist             { method meshWave; }
'''


def fv_solution(c, flavour):
    pref = '    pRefCell        0;        // no boundary fixes p: pin the level\n    pRefValue       0;\n' if c['periodic'] else ''
    pcorr = '''    pcorr
    {
        solver          GAMG;
        smoother        GaussSeidel;
        tolerance       1e-10;
        relTol          0;
    }

''' if flavour == 'foundation' else ''
    resid = ('' if c['periodic'] else '        p               1e-7;\n        U               1e-8;\n')
    rc = ('    // No residualControl: p and Uy are zero here, so their scaled residuals are round-off noise\n'
          '    // and never fall. The run stops at endTime; check that Ux residual and dp/dx have levelled off.\n'
          if c['periodic'] else '    residualControl\n    {\n' + resid + '    }\n')
    return f'''solvers
{{
    p
    {{
        solver          GAMG;
        smoother        GaussSeidel;
        tolerance       1e-10;
        relTol          0.05;
    }}

{pcorr}    U
    {{
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-12;
        relTol          0.1;
    }}
}}

SIMPLE
{{
    consistent      yes;      // SIMPLEC
    nNonOrthogonalCorrectors 0;
{pref}
{rc}
}}

relaxationFactors
{{
    equations
    {{
        U               0.9;
    }}
}}
'''


def control(c, flavour):
    app = 'application     simpleFoam;' if flavour == 'esi' else 'solver          incompressibleFluid;'
    x = c['L'] / 2 if c['periodic'] else 15.0
    return f'''{app}

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {3000 if c['periodic'] else 20000};{'      // fixed iteration count (see fvSolution)' if c['periodic'] else '     // max SIMPLE iterations; residualControl stops earlier'}
deltaT          1;
writeControl    timeStep;
writeInterval   {3000 if c['periodic'] else 20000};
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;

// Profile across the channel at x = {x:g} m (sampled after the run, see Allrun)
'''


def sample_lines(c):
    x = c['L'] / 2 if c['periodic'] else 15.0
    return f'''type                sets;
libs                (sampling);
interpolationScheme cellPoint;
setFormat           raw;
fields              (U);

sets
{{
    profile           // u(y) across the channel at x = {x:g}
    {{
        type        uniform;
        axis        y;
        start       ({x:g} 0 0.05);
        end         ({x:g} 1 0.05);
        nPoints     101;
    }}
    centreline        // u(x) along y = 0.5
    {{
        type        uniform;
        axis        x;
        start       (0 0.5 0.05);
        end         ({c['L']:g} 0.5 0.05);
        nPoints     {201 if not c['periodic'] else 11};
    }}
}}
'''


def allrun(name, c, flavour):
    x = c['L'] / 2 if c['periodic'] else 15.0
    if flavour == 'esi':
        solve = 'simpleFoam > log.simpleFoam 2>&1'
        post = ('postProcess -func sampleLines -latestTime > log.sample 2>&1\n'
                'simpleFoam -postProcess -func wallShearStress -latestTime > log.wallShearStress 2>&1')
        log = 'log.simpleFoam'
    else:
        solve = 'foamRun > log.foamRun 2>&1'
        post = (f'foamPostProcess -func "graphUniform(start=({x:g} 0 0.05), end=({x:g} 1 0.05), nPoints=101, fields=(U))" -latestTime > log.graph 2>&1\n'
                'foamPostProcess -solver incompressibleFluid -func wallShearStress -latestTime > log.wallShearStress 2>&1')
        log = 'log.foamRun'
    return f'''#!/bin/sh
# L1-P02 {name}: OpenFOAM {"ESI (openfoam.com)" if flavour == "esi" else "Foundation (openfoam.org v13/v14)"} syntax.
cd "${{0%/*}}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
{solve}
{post}
touch case.foam
grep "converged in" {log} || echo "Not converged within endTime - check {log}"
'''


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)


def main():
    for flavour in ('esi', 'foundation'):
        for name, c in CASES.items():
            d = os.path.join(OUT, f'openfoam-{flavour}', name)
            write(f'{d}/system/blockMeshDict', head(flavour, 'dictionary', 'system', 'blockMeshDict') + block_mesh(c).replace('{scale}', 'scale' if flavour == 'esi' else 'convertToMeters') + END)
            write(f'{d}/0/U', head(flavour, 'volVectorField', '0', 'U') + field_U(c) + END)
            write(f'{d}/0/p', head(flavour, 'volScalarField', '0', 'p') + field_p(c) + END)
            write(f'{d}/system/fvSchemes', head(flavour, 'dictionary', 'system', 'fvSchemes') + FV_SCHEMES + END)
            write(f'{d}/system/fvSolution', head(flavour, 'dictionary', 'system', 'fvSolution') + fv_solution(c, flavour) + END)
            write(f'{d}/system/controlDict', head(flavour, 'dictionary', 'system', 'controlDict') + control(c, flavour) + END)
            if flavour == 'esi':
                write(f'{d}/system/sampleLines', head(flavour, 'dictionary', 'system', 'sampleLines') + sample_lines(c) + END)
                write(f'{d}/constant/transportProperties', head(flavour, 'dictionary', 'constant', 'transportProperties') +
                      'transportModel  Newtonian;\n\nnu              0.01;     // nu = mu/rho = 0.01/1 [m2/s]\n' + END)
                write(f'{d}/constant/turbulenceProperties', head(flavour, 'dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
                if c['force']:
                    write(f'{d}/system/fvOptions', head(flavour, 'dictionary', 'system', 'fvOptions') +
                          'momentumSource\n{\n    type            meanVelocityForce;\n    selectionMode   all;\n    fields          (U);\n    Ubar            (1 0 0);   // mean velocity to hold [m/s]\n}\n' + END)
            else:
                write(f'{d}/constant/physicalProperties', head(flavour, 'dictionary', 'constant', 'physicalProperties') +
                      'viscosityModel  constant;\n\nnu              0.01;     // nu = mu/rho = 0.01/1 [m2/s]\n' + END)
                write(f'{d}/constant/momentumTransport', head(flavour, 'dictionary', 'constant', 'momentumTransport') + 'simulationType  laminar;\n' + END)
                if c['force']:
                    write(f'{d}/system/fvConstraints', head(flavour, 'dictionary', 'system', 'fvConstraints') +
                          'meanVelocityForce\n{\n    type            meanVelocityForce;\n    select          all;       // v9 and older: selectionMode all;\n    Ubar            (1 0 0);   // mean velocity to hold [m/s]\n}\n' + END)
            write(f'{d}/Allrun', allrun(name, c, flavour)); os.chmod(f'{d}/Allrun', 0o755)
            write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh postProcessing [1-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)

    # Fluent meshes (same writer that reproduces the P01 meshes)
    mdir = os.path.join(OUT, 'fluent-meshes'); os.makedirs(mdir, exist_ok=True)
    w = os.path.join(ROOT, 'tools/fluent_msh2d.py')
    for L, nx, ny, name in ((1, 4, 20, 'channel_periodic_4x20.msh'), (1, 8, 40, 'channel_periodic_8x40.msh'), (20, 200, 20, 'channel_developing_200x20.msh'), (20, 400, 40, 'channel_developing_400x40.msh')):
        subprocess.run([sys.executable, w, 'channel', str(L), '1', str(nx), str(ny), os.path.join(mdir, name)], check=True)
    print('wrote cases/L1-P02')


if __name__ == '__main__':
    main()
