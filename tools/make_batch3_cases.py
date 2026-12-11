#!/usr/bin/env python3
"""Write the OpenFOAM cases (ESI and Foundation) for three problems with exact answers:

  L1-P05  impulsively started plate (Stokes' first problem)      cases/L1-P05/openfoam-{esi,foundation}/stokes1
  L1-P06  oscillating plate (Stokes' second problem)            cases/L1-P06/openfoam-{esi,foundation}/stokes2
  L3-P06  transient conduction in a slab (Fourier series)        cases/L3-P06/openfoam-{esi,foundation}/slab

All three are 1D problems on a one-cell-wide strip. L1-P05/P06: pimpleFoam (ESI) / foamRun incompressibleFluid
(Foundation), cyclic left/right, plate at y = 0, slip top. L3-P06: laplacianFoam (ESI) / foamRun functions + the
scalarTransport function object with zero velocity (Foundation), faces at y = 0 and y = 0.1 m held at 400 K.
Usage (repository root): python3 tools/make_batch3_cases.py
"""
import os, shutil, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def hdr(cls, obj, loc, fork, title):
    v = '    version     2.0;\n' if fork == 'esi' else ''
    who = 'OpenFOAM ESI (openfoam.com)' if fork == 'esi' else 'OpenFOAM Foundation (openfoam.org) v13/v14'
    return (f'/*--------------------------------*- C++ -*----------------------------------*\\\n  {title} - CFD Learning (MWI), {who}\n'
            f'\\*---------------------------------------------------------------------------*/\nFoamFile\n{{\n{v}    format      ascii;\n'
            f'    class       {cls};\n    location    "{loc}";\n    object      {obj};\n}}\n\n')

def write(d, rel, s, exe=False):
    p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s + '\n// ************************************************************************* //\n')
    if exe: os.chmod(p, 0o755)

def script(d, rel, s):
    p = os.path.join(d, rel); open(p, 'w').write(s); os.chmod(p, 0o755)

def block(H, ny, W=0.1, sides='cyclic'):
    if sides == 'cyclic':
        lr = ('    left   { type cyclic; neighbourPatch right; faces ((0 4 7 3)); }\n'
              '    right  { type cyclic; neighbourPatch left;  faces ((1 2 6 5)); }\n')
    else:
        lr = '    sides  { type patch; faces ((0 4 7 3) (1 2 6 5)); }\n'
    return (f'scale 1;\n\nvertices ( (0 0 0) ({W} 0 0) ({W} {H} 0) (0 {H} 0)  (0 0 0.01) ({W} 0 0.01) ({W} {H} 0.01) (0 {H} 0.01) );\n\n'
            f'blocks   ( hex (0 1 2 3 4 5 6 7) (1 {ny} 1) simpleGrading (1 1 1) );   // ny is changed by the run script\n\n'
            'boundary\n(\n    plate  { type wall;  faces ((0 1 5 4)); }\n    top    { type patch; faces ((3 7 6 2)); }\n' + lr +
            '    frontAndBack { type empty; faces ((0 3 2 1) (4 5 6 7)); }\n);\n')

def flow_case(pid, name, title, H, ny, endTime, dt, writeInterval, plate_u, nu, notes):
    for fork in ('esi', 'foundation'):
        d = os.path.join(ROOT, f'cases/{pid}/openfoam-{fork}/{name}')
        if os.path.isdir(d): shutil.rmtree(d)
        h = lambda c, o, l: hdr(c, o, l, fork, title)
        write(d, 'system/blockMeshDict', h('dictionary', 'blockMeshDict', 'system') + block(H, ny))
        write(d, '0/U', h('volVectorField', 'U', '0') + 'dimensions      [0 1 -1 0 0 0 0];\n\ninternalField   uniform (0 0 0);   // fluid at rest\n\nboundaryField\n{\n'
              f'    plate        {plate_u}\n    top          {{ type slip; }}   // far from the plate: no shear\n'
              '    left         { type cyclic; }\n    right        { type cyclic; }\n    frontAndBack { type empty; }\n}\n')
        write(d, '0/p', h('volScalarField', 'p', '0') + 'dimensions      [0 2 -2 0 0 0 0];\n\ninternalField   uniform 0;\n\nboundaryField\n{\n'
              '    plate        { type zeroGradient; }\n    top          { type fixedValue; value uniform 0; }   // sets the pressure level\n'
              '    left         { type cyclic; }\n    right        { type cyclic; }\n    frontAndBack { type empty; }\n}\n')
        if fork == 'esi':
            write(d, 'constant/transportProperties', h('dictionary', 'transportProperties', 'constant') + f'transportModel  Newtonian;\n\nnu              {nu};    // m2/s (rho = 1, mu = {nu})\n')
            write(d, 'constant/turbulenceProperties', h('dictionary', 'turbulenceProperties', 'constant') + 'simulationType  laminar;\n')
        else:
            write(d, 'constant/physicalProperties', h('dictionary', 'physicalProperties', 'constant') + f'viscosityModel  constant;\n\nnu              {nu};    // m2/s (rho = 1, mu = {nu})\n')
            write(d, 'constant/momentumTransport', h('dictionary', 'momentumTransport', 'constant') + 'simulationType  laminar;\n')
        app = 'application     pimpleFoam;' if fork == 'esi' else 'solver          incompressibleFluid;'
        write(d, 'system/controlDict', h('dictionary', 'controlDict', 'system') + f'{app}\n\nstartFrom       startTime;\nstartTime       0;\nstopAt          endTime;\n'
              f'endTime         {endTime};\n\ndeltaT          {dt};          // changed by the run script for the time-step study\n\n'
              f'writeControl    adjustableRunTime;\nwriteInterval   {writeInterval};\npurgeWrite      0;\nwriteFormat     ascii;\nwritePrecision  10;\n'
              'writeCompression off;\ntimeFormat      general;\ntimePrecision   8;\nrunTimeModifiable false;\nadjustTimeStep  no;\n')
        write(d, 'system/fvSchemes', h('dictionary', 'fvSchemes', 'system') + 'ddtSchemes\n{\n    default         backward;   // second order in time; the run script also tries Euler\n}\n\n'
              'gradSchemes\n{\n    default         Gauss linear;\n}\n\ndivSchemes\n{\n    default         none;\n    div(phi,U)      Gauss linear;   // phi is zero here: no convection\n'
              '    div((nuEff*dev2(T(grad(U))))) Gauss linear;\n    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;\n}\n\nlaplacianSchemes\n{\n    default         Gauss linear corrected;\n}\n\n'
              'interpolationSchemes\n{\n    default         linear;\n}\n\nsnGradSchemes\n{\n    default         corrected;\n}\n')
        pc = '    pcorr\n    {\n        $p;\n        relTol          0;\n    }\n' if fork == 'foundation' else ''
        write(d, 'system/fvSolution', h('dictionary', 'fvSolution', 'system') + 'solvers\n{\n    p\n    {\n        solver          PCG;\n        preconditioner  DIC;\n        tolerance       1e-10;\n        relTol          0;\n    }\n'
              '    pFinal\n    {\n        $p;\n    }\n' + pc + '    "(U|UFinal)"\n    {\n        solver          PBiCGStab;\n        preconditioner  DILU;\n        tolerance       1e-12;\n        relTol          0;\n    }\n}\n\n'
              'PIMPLE\n{\n    nOuterCorrectors 1;\n    nCorrectors     2;\n    nNonOrthogonalCorrectors 0;\n}\n')
        run = 'pimpleFoam > log.solver 2>&1' if fork == 'esi' else 'foamRun > log.solver 2>&1'
        script(d, 'Allrun', f'#!/bin/sh\n# {title}: {notes}\ncd "${{0%/*}}" || exit 1\nblockMesh > log.blockMesh 2>&1\ncheckMesh > log.checkMesh 2>&1\n{run}\n'
               'touch case.foam\necho "done: $(ls -d [0-9]* | sort -g | tail -1) s"\n')
        script(d, 'Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf [1-9]* 0.[0-9]* constant/polyMesh postProcessing log.* case.foam\n')
        print('wrote', os.path.relpath(d, ROOT))

# L1-P05: plate jumps to U0 = 1 m/s at t = 0; nu = 0.01; exact u/U0 = erfc(y / (2 sqrt(nu t))).
flow_case('L1-P05', 'stokes1', "Impulsively started plate (Stokes' first problem)", H=1, ny=100, endTime=2, dt=0.01, writeInterval=0.25,
          plate_u='{ type fixedValue; value uniform (1 0 0); }   // moves at 1 m/s from t = 0',
          nu=0.01, notes='plate at 1 m/s from t = 0, nu = 0.01 m2/s, 2 s')

# L1-P06: plate velocity U0 sin(omega t), omega = 2 pi (T = 1 s); nu = 0.01; 10 cycles. A table, so both forks read it the same way.
pts = ' '.join(f'({k*0.005:.3f} ({math.sin(2*math.pi*k*0.005):.9f} 0 0))' for k in range(0, 2001))
flow_case('L1-P06', 'stokes2', "Oscillating plate (Stokes' second problem)", H=0.5, ny=200, endTime=10, dt=0.01, writeInterval=0.025,
          plate_u='{ type uniformFixedValue; uniformValue table ( ' + pts + ' ); }   // U0 sin(2 pi t), 200 points per cycle, linear in between',
          nu=0.01, notes='plate velocity sin(2 pi t) m/s, nu = 0.01 m2/s, 10 cycles')

# L3-P06: slab 0.1 m thick (half-thickness L = 0.05 m), alpha = 1e-5 m2/s, T0 = 300 K, both faces 400 K from t = 0.
title = 'Transient conduction in a slab'
for fork in ('esi', 'foundation'):
    d = os.path.join(ROOT, f'cases/L3-P06/openfoam-{fork}/slab')
    if os.path.isdir(d): shutil.rmtree(d)
    h = lambda c, o, l: hdr(c, o, l, fork, title)
    write(d, 'system/blockMeshDict', h('dictionary', 'blockMeshDict', 'system') + block(0.1, 40, W=0.01, sides='patch').replace('top    { type patch;', 'top    { type wall;'))
    T_bc = ('    plate        { type fixedValue; value uniform 400; }   // face y = 0\n    top          { type fixedValue; value uniform 400; }   // face y = 0.1 m\n'
            '    sides        { type zeroGradient; }                   // insulated: 1D conduction\n    frontAndBack { type empty; }\n')
    write(d, '0/T', h('volScalarField', 'T', '0') + 'dimensions      [0 0 0 1 0 0 0];\n\ninternalField   uniform 300;   // initial temperature\n\nboundaryField\n{\n' + T_bc + '}\n')
    fs = ('ddtSchemes\n{\n    default         Euler;   // the run script also tries backward\n}\n\ngradSchemes\n{\n    default         Gauss linear;\n}\n\n'
          'divSchemes\n{\n    default         none;\n    div(phi,T)      Gauss linear;   // phi is zero (Foundation function object only)\n}\n\n'
          'laplacianSchemes\n{\n    default         Gauss linear corrected;\n}\n\ninterpolationSchemes\n{\n    default         linear;\n}\n\nsnGradSchemes\n{\n    default         corrected;\n}\n')
    common = ('startFrom       startTime;\nstartTime       0;\nstopAt          endTime;\nendTime         1000;\n\ndeltaT          2.5;   // changed by the run script\n\n'
              'writeControl    adjustableRunTime;\nwriteInterval   25;\npurgeWrite      0;\nwriteFormat     ascii;\nwritePrecision  10;\nwriteCompression off;\n'
              'timeFormat      general;\ntimePrecision   8;\nrunTimeModifiable false;\n')
    if fork == 'esi':
        write(d, 'constant/transportProperties', h('dictionary', 'transportProperties', 'constant') + 'DT              1e-5;   // thermal diffusivity alpha = k / (rho cp) = 16 / (8000 x 200), m2/s\n')
        write(d, 'system/controlDict', h('dictionary', 'controlDict', 'system') + 'application     laplacianFoam;\n\n' + common)
        write(d, 'system/fvSchemes', h('dictionary', 'fvSchemes', 'system') + fs)
        write(d, 'system/fvSolution', h('dictionary', 'fvSolution', 'system') + 'solvers\n{\n    T\n    {\n        solver          PCG;\n        preconditioner  DIC;\n        tolerance       1e-12;\n        relTol          0;\n    }\n}\n\n'
              'SIMPLE\n{\n    nNonOrthogonalCorrectors 0;\n}\n')
        run = 'laplacianFoam > log.solver 2>&1'
    else:
        write(d, '0/U', h('volVectorField', 'U', '0') + 'dimensions      [0 1 -1 0 0 0 0];\n\ninternalField   uniform (0 0 0);   // solid: no flow (U is read, not solved)\n\nboundaryField\n{\n'
              '    ".*"         { type noSlip; }\n    sides        { type zeroGradient; }\n    frontAndBack { type empty; }\n}\n')
        write(d, '0/p', h('volScalarField', 'p', '0') + 'dimensions      [0 2 -2 0 0 0 0];\n\ninternalField   uniform 0;\n\nboundaryField\n{\n    ".*"         { type zeroGradient; }\n    frontAndBack { type empty; }\n}\n')
        write(d, 'constant/physicalProperties', h('dictionary', 'physicalProperties', 'constant') + 'viscosityModel  constant;\n\nnu              1;      // not used: the velocity is not solved\n')
        write(d, 'constant/momentumTransport', h('dictionary', 'momentumTransport', 'constant') + 'simulationType  laminar;\n')
        write(d, 'system/controlDict', h('dictionary', 'controlDict', 'system') + 'solver          functions;      // only the function objects run\nsubSolver       incompressibleFluid;\n\n' + common +
              '\nfunctions\n{\n    #includeFunc scalarTransport(T, diffusivity=constant, D=1e-5)   // D = alpha = 1e-5 m2/s\n}\n')
        write(d, 'system/fvSchemes', h('dictionary', 'fvSchemes', 'system') + fs.replace('}\n\nlaplacianSchemes', '    div(phi,U)      Gauss linear;\n}\n\nlaplacianSchemes', 1))
        write(d, 'system/fvSolution', h('dictionary', 'fvSolution', 'system') + 'solvers\n{\n    T\n    {\n        solver          PBiCGStab;   // scalarTransport builds an asymmetric matrix (div term, U = 0)\n        preconditioner  DILU;\n        tolerance       1e-12;\n        relTol          0;\n    }\n}\n\n'
              'PIMPLE\n{\n    pRefCell        0;\n    pRefValue       0;   // required by the sub-solver; nothing is solved\n}\n')
        run = 'foamRun > log.solver 2>&1'
    script(d, 'Allrun', f'#!/bin/sh\n# {title}: alpha = 1e-5 m2/s, 0.1 m thick, 300 K initially, faces at 400 K from t = 0, 1000 s\ncd "${{0%/*}}" || exit 1\n'
           f'blockMesh > log.blockMesh 2>&1\ncheckMesh > log.checkMesh 2>&1\n{run}\ntouch case.foam\necho "done: $(ls -d [0-9]* | sort -g | tail -1) s"\n')
    script(d, 'Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf [1-9]* 0.[0-9]* constant/polyMesh postProcessing log.* case.foam\n')
    print('wrote', os.path.relpath(d, ROOT))
