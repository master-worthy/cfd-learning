#!/usr/bin/env python3
"""Write the L9-P01 OpenFOAM cases (ESI and Foundation): inviscid flow in a planar converging-diverging nozzle.
Half nozzle (symmetry on y = 0), h(x) = 0.1 (1 + 2 (x - 0.5)^2), 0 <= x <= 1. Normalised gas R = 1, Cp = 3.5 (gamma 1.4),
inlet total state p0 = 1, T0 = 1. Two cases: supersonicExit (outlet extrapolated) and shockInNozzle (outlet p = 0.826067,
which puts the quasi-1D normal shock at x = 0.75). supersonicExit starts from the exact quasi-1D solution (init_fields.py); shockInNozzle starts from the quasi-1D solution
with the shock deliberately at x = 0.65 (init_fields.py 0.65), so the shock has to move to where the back pressure puts it.
Usage (repository root): python3 tools/make_l9p01_cases.py"""
import os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE = 'Converging-diverging nozzle - CFD Learning (MWI), L9-P01'
PB = 0.826067
def hdr(fork, cls, loc, obj):
    ver = 'v2412' if fork == 'esi' else '13'
    site = 'www.openfoam.com' if fork == 'esi' else 'openfoam.org'
    return (f'/*--------------------------------*- C++ -*----------------------------------*\\\n  {TITLE}\n'
            f'  OpenFOAM {ver} ({site})\n\\*---------------------------------------------------------------------------*/\n'
            f'FoamFile\n{{\n    format      ascii;\n    class       {cls};\n    location    "{loc}";\n    object      {obj};\n}}\n\n')
def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(txt)
def hfun(x): return 0.1 * (1 + 2 * (x - 0.5) ** 2)
def block_mesh(fork):
    pts = ' '.join(f'({x:.4f} {hfun(x):.6f} {z})' for z in (0, 0.01) for x in [i / 40 for i in range(1, 40)][:0]) # unused
    edges = []
    for z, (a, b) in ((0, (3, 2)), (0.01, (7, 6))):
        inner = ' '.join(f'({i/40:.4f} {hfun(i/40):.8f} {z})' for i in range(1, 40))
        edges.append(f'    polyLine {a} {b} ({inner})')
    return hdr(fork, 'dictionary', 'system', 'blockMeshDict') + f'''// Half nozzle: y = 0 is the symmetry line, the top edge follows h(x) = 0.1 (1 + 2 (x - 0.5)^2).
nx 100;
ny 10;
vertices
(
    (0 0 0) (1 0 0) (1 {hfun(1):.6f} 0) (0 {hfun(0):.6f} 0)
    (0 0 0.01) (1 0 0.01) (1 {hfun(1):.6f} 0.01) (0 {hfun(0):.6f} 0.01)
);
blocks ( hex (0 1 2 3 4 5 6 7) ($nx $ny 1) simpleGrading (1 1 1) );
edges
(
{chr(10).join(edges)}
);
boundary
(
    inlet        {{ type patch;          faces ((0 4 7 3)); }}
    outlet       {{ type patch;          faces ((1 2 6 5)); }}
    wall         {{ type wall;           faces ((3 7 6 2)); }}
    axis         {{ type symmetryPlane;  faces ((0 1 5 4)); }}
    frontAndBack {{ type empty;          faces ((0 3 2 1) (4 5 6 7)); }}
);
'''
INIT = '''#!/usr/bin/env python3
"""Write 0/p, 0/T and 0/U internal fields from an exact quasi-1D solution, for an nx x ny blockMesh of this nozzle
(cells numbered x fastest). No argument: fully supersonic diverging part. With an argument xs: a normal shock at x = xs
and subsonic flow behind it. Usage: python3 init_fields.py [xs]   (reads nx, ny from system/blockMeshDict)"""
import re, math, sys
g = 1.4
XS = float(sys.argv[1]) if len(sys.argv) > 1 else None
txt = open('system/blockMeshDict').read()
nx = int(re.search(r'^nx (\\d+);', txt, re.M).group(1)); ny = int(re.search(r'^ny (\\d+);', txt, re.M).group(1))
def am(M): return (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1)))
def mach(ar, sup):
    a, b = (1.0, 50.0) if sup else (1e-9, 1.0)
    for _ in range(100):
        m = 0.5 * (a + b)
        if (am(m) > ar) == sup: b = m
        else: a = m
    return 0.5 * (a + b)
AR = lambda x: 1 + 2 * (x - 0.5) ** 2
r0 = 1.0
if XS is not None:   # total-pressure ratio across the normal shock at XS
    M1 = mach(AR(XS), True)
    r0 = ((g + 1) / 2 * M1 ** 2 / (1 + (g - 1) / 2 * M1 ** 2)) ** (g / (g - 1)) * (2 * g / (g + 1) * M1 ** 2 - (g - 1) / (g + 1)) ** (-1 / (g - 1))
p, T, U = [], [], []
for i in range(nx):
    x = (i + 0.5) / nx
    if XS is not None and x > XS: M, p0 = mach(AR(x) * r0, False), r0
    else: M, p0 = mach(AR(x), x > 0.5), 1.0
    f = 1 + (g - 1) / 2 * M * M
    p.append(p0 * f ** (-g / (g - 1))); T.append(1 / f); U.append(M * math.sqrt(g / f))
def put(name, vals, vec=False):
    s = open('0/' + name).read()
    n = nx * ny
    body = '\\n'.join((f'({vals[k % nx]:.8g} 0 0)' if vec else f'{vals[k % nx]:.8g}') for k in range(n))
    kind = 'List<vector>' if vec else 'List<scalar>'
    s = re.sub(r'internalField\\s+uniform[^;]*;', f'internalField   nonuniform {kind}\\n{n}\\n(\\n{body}\\n);', s)
    open('0/' + name, 'w').write(s)
put('p', p); put('T', T); put('U', U, True)
'''
def fields(fork, case):
    psi = 'thermo:psi' if fork == 'esi' else 'psi'
    out_p = '{ type zeroGradient; }   // supersonic exit: nothing travels upstream' if case == 'supersonicExit' else \
        f'{{ type fixedValue; value uniform {PB}; }}   // back pressure'
    f = {}
    p_int = 1
    f['p'] = hdr(fork, 'volScalarField', '0', 'p') + f'''dimensions      [1 -1 -2 0 0 0 0];
internalField   uniform {p_int};
boundaryField
{{
    inlet        {{ type totalPressure; p0 uniform 1; psi {psi}; gamma 1.4; value uniform 1; }}
    outlet       {out_p}
    wall         {{ type zeroGradient; }}
    axis         {{ type symmetryPlane; }}
    frontAndBack {{ type empty; }}
}}
'''
    f['T'] = hdr(fork, 'volScalarField', '0', 'T') + '''dimensions      [0 0 0 1 0 0 0];
internalField   uniform 1;
boundaryField
{
    inlet        { type totalTemperature; T0 uniform 1; gamma 1.4; value uniform 1; }
    outlet       { type inletOutlet; inletValue uniform 1; value uniform 1; }
    wall         { type zeroGradient; }
    axis         { type symmetryPlane; }
    frontAndBack { type empty; }
}
'''
    f['U'] = hdr(fork, 'volVectorField', '0', 'U') + '''dimensions      [0 1 -1 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{
    inlet        { type pressureInletOutletVelocity; value uniform (0 0 0); }
    outlet       { type zeroGradient; }
    wall         { type slip; }
    axis         { type symmetryPlane; }
    frontAndBack { type empty; }
}
'''
    return f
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
    thermodynamics { Cp 3.5; HF 0; }        // gamma = 1.4
    transport      { mu 0; Pr 1; }          // inviscid (Euler equations)
}
'''
def control(fork, case):
    end = 6 if case == 'supersonicExit' else 12
    t0 = end - 3
    app = 'application     rhoCentralFoam;' if fork == 'esi' else 'solver          shockFluid;'
    libs = '(fieldFunctionObjects)' if fork == 'esi' else '("libfieldFunctionObjects.so")'
    sel = lambda p: f'regionType      patch;\n        name            {p};' if fork == 'esi' else f'select          patch;\n        patch           {p};'
    mf = lambda n, p: f'''    {n}
    {{
        type            surfaceFieldValue;
        libs            {libs};
        writeControl    timeStep;
        writeInterval   100;
        log             false;
        {sel(p)}
        operation       sum;
        fields          (phi);
        writeFields     false;
    }}
'''
    return hdr(fork, 'dictionary', 'system', 'controlDict') + f'''{app}
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {end};
deltaT          1e-4;
writeControl    {'adjustable' if fork == 'esi' else 'adjustableRunTime'};
writeInterval   1;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  yes;
maxCo           0.3;
maxDeltaT       1;
functions
{{
{mf('inletFlow', 'inlet')}{mf('outletFlow', 'outlet')}    fieldAverage1      // the choked throat traps start-up sound waves upstream: average over the last 3 time units
    {{
        type            fieldAverage;
        libs            {libs};
        timeStart       {t0};
        writeControl    writeTime;
        fields
        (
            p {{ mean on; prime2Mean off; base time; }}
            T {{ mean on; prime2Mean off; base time; }}
            U {{ mean on; prime2Mean off; base time; }}
        );
    }}
}}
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
SOL = {'esi': '''solvers
{
    "(rho|rhoU|rhoE)" { solver diagonal; }
    U { solver smoothSolver; smoother GaussSeidel; nSweeps 2; tolerance 1e-09; relTol 0.01; }
    e { $U; tolerance 1e-10; relTol 0; }
}
''', 'foundation': '''PIMPLE
{
    nOuterCorrectors 1;     // one pass, as rhoCentralFoam
}
solvers
{
    "(rho|rhoU|rhoE).*" { solver diagonal; }
    "U.*" { solver smoothSolver; smoother GaussSeidel; nSweeps 2; tolerance 1e-09; relTol 0.01; }
    "e.*" { $U; tolerance 1e-10; relTol 0; }
}
'''}
def allrun(fork, case):
    s = 'rhoCentralFoam' if fork == 'esi' else 'foamRun'
    pp = 'postProcess' if fork == 'esi' else 'foamPostProcess'
    return f'''#!/bin/sh
# L9-P01 converging-diverging nozzle, case {case}, OpenFOAM {'ESI' if fork == 'esi' else 'Foundation (openfoam.org) v13'}: marched in time to a steady state.
cd "${{0%/*}}" || exit 1
rm -rf 0 && cp -r 0.orig 0                  # fresh initial fields every run
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
{'python3 init_fields.py                       # start from the exact quasi-1D supersonic solution' if case == 'supersonicExit' else 'python3 init_fields.py 0.65                  # start with a quasi-1D shock at x = 0.65 (the wrong place): the back pressure must move it'}
{s} > log.solver 2>&1
{pp} -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
tail -1 postProcessing/outletFlow/0/surfaceFieldValue.dat   # mass flow through the half nozzle (x2 for the full nozzle)
'''
for fork in ('esi', 'foundation'):
    for case in ('supersonicExit', 'shockInNozzle'):
        d = os.path.join(ROOT, f'cases/L9-P01/openfoam-{fork}/{case}')
        for k, v in fields(fork, case).items(): w(f'{d}/0.orig/{k}', v)
        if fork == 'esi':
            w(f'{d}/constant/thermophysicalProperties', hdr(fork, 'dictionary', 'constant', 'thermophysicalProperties') + THERMO.replace('HF', 'Hf'))
            w(f'{d}/constant/turbulenceProperties', hdr(fork, 'dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n')
        else:
            w(f'{d}/constant/physicalProperties', hdr(fork, 'dictionary', 'constant', 'physicalProperties') + THERMO.replace('HF', 'hf'))
            w(f'{d}/constant/momentumTransport', hdr(fork, 'dictionary', 'constant', 'momentumTransport') + 'simulationType  laminar;\n')
        w(f'{d}/system/blockMeshDict', block_mesh(fork))
        w(f'{d}/system/controlDict', control(fork, case))
        w(f'{d}/system/fvSchemes', hdr(fork, 'dictionary', 'system', 'fvSchemes') + SCHEMES)
        w(f'{d}/system/fvSolution', hdr(fork, 'dictionary', 'system', 'fvSolution') + SOL[fork])
        w(f'{d}/init_fields.py', INIT)
        w(f'{d}/Allrun', allrun(fork, case)); os.chmod(f'{d}/Allrun', 0o755)
        w(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0 constant/polyMesh postProcessing [1-9]* 0.[0-9]* log.* case.foam\n')
        os.chmod(f'{d}/Allclean', 0o755)
print('written')
