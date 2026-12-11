#!/usr/bin/env python3
"""Write the OpenFOAM cases (ESI and Foundation) for two more exact-answer problems:

  L3-P07  heat generation in a slab (steady, uniform volumetric source)   cases/L3-P07/openfoam-{esi,foundation}/{symmetric,asymmetric}
  L4-P06  pulsatile channel flow (Womersley, oscillating body force)     cases/L4-P06/openfoam-{esi,foundation}/womersley

L3-P07: 0.1 m slab, k = 16 W/(m K), rho cp = 1.6e6 J/(m3 K) (alpha = 1e-5 m2/s), q''' = 1e6 W/m3, so the temperature source is
q'''/(rho cp) = 0.625 K/s. Faces 300/300 K (symmetric) or 300/350 K (asymmetric). ESI: laplacianFoam (steadyState) + fvOptions
scalarSemiImplicitSource. Foundation: foamRun functions + scalarTransport function object + fvModels semiImplicitSource.
L4-P06: channel H = 1 m (walls at y = 0 and 1), strip 0.1 m wide with cyclic sides, nu = 0.1 m2/s, body force G cos(2 pi t) in x,
G = 1 m/s2 (a kinematic pressure gradient -dp/dx), 10 periods. ESI: pimpleFoam + fvOptions vectorSemiImplicitSource with a
table; Foundation: foamRun incompressibleFluid + fvModels semiImplicitSource with a table.
Usage (repository root): python3 tools/make_batch4_cases.py
"""
import os, shutil, math
from make_batch3_cases import hdr, write, script, block, ROOT

def table(f, n, dt, vec):
    if vec: return '( ' + ' '.join(f'({k*dt:.4f} ({f(k*dt):.9f} 0 0))' for k in range(n + 1)) + ' )'
    return '( ' + ' '.join(f'({k*dt:.4f} {f(k*dt):.9f})' for k in range(n + 1)) + ' )'

# ---------------- L3-P07 ----------------
title = 'Heat generation in a slab'
for fork in ('esi', 'foundation'):
    for name, T2 in (('symmetric', 300), ('asymmetric', 350)):
        d = os.path.join(ROOT, f'cases/L3-P07/openfoam-{fork}/{name}')
        if os.path.isdir(d): shutil.rmtree(d)
        h = lambda c, o, l: hdr(c, o, l, fork, title)
        write(d, 'system/blockMeshDict', h('dictionary', 'blockMeshDict', 'system') + block(0.1, 40, W=0.01, sides='patch').replace('top    { type patch;', 'top    { type wall;'))
        write(d, '0/T', h('volScalarField', 'T', '0') + f'dimensions      [0 0 0 1 0 0 0];\n\ninternalField   uniform 300;\n\nboundaryField\n{{\n'
              f'    plate        {{ type fixedValue; value uniform 300; }}   // face y = 0\n    top          {{ type fixedValue; value uniform {T2}; }}   // face y = 0.1 m\n'
              '    sides        { type zeroGradient; }                   // insulated: 1D conduction\n    frontAndBack { type empty; }\n}\n')
        fs = ('ddtSchemes\n{\n    default         steadyState;\n}\n\ngradSchemes\n{\n    default         Gauss linear;\n}\n\ndivSchemes\n{\n    default         none;\n'
              '    div(phi,T)      Gauss linear;\n    div(phi,U)      Gauss linear;\n}\n\nlaplacianSchemes\n{\n    default         Gauss linear corrected;\n}\n\n'
              'interpolationSchemes\n{\n    default         linear;\n}\n\nsnGradSchemes\n{\n    default         corrected;\n}\n')
        common = ('startFrom       startTime;\nstartTime       0;\nstopAt          endTime;\nendTime         2;\n\ndeltaT          1;   // steady: two passes\n\n'
                  'writeControl    timeStep;\nwriteInterval   2;\npurgeWrite      0;\nwriteFormat     ascii;\nwritePrecision  10;\nwriteCompression off;\n'
                  'timeFormat      general;\ntimePrecision   8;\nrunTimeModifiable false;\n')
        src_note = '// q\'\'\' / (rho cp) = 1e6 / 1.6e6 = 0.625 K/s: laplacianFoam and scalarTransport solve for T with diffusivity alpha, so the source is in K/s'
        if fork == 'esi':
            write(d, 'constant/transportProperties', h('dictionary', 'transportProperties', 'constant') + 'DT              1e-5;   // alpha = k / (rho cp) = 16 / 1.6e6 m2/s\n')
            write(d, 'system/controlDict', h('dictionary', 'controlDict', 'system') + 'application     laplacianFoam;\n\n' + common)
            write(d, 'system/fvOptions', h('dictionary', 'fvOptions', 'system') + f'{src_note}\nheatSource\n{{\n    type            scalarSemiImplicitSource;\n    selectionMode   all;\n'
                  '    volumeMode      specific;        // per unit volume\n    injectionRateSuSp\n    {\n        T           (0.625 0);    // (explicit Su, implicit Sp)\n    }\n}\n')
            write(d, 'system/fvSolution', h('dictionary', 'fvSolution', 'system') + 'solvers\n{\n    T\n    {\n        solver          PCG;\n        preconditioner  DIC;\n        tolerance       1e-14;\n        relTol          0;\n    }\n}\n\n'
                  'SIMPLE\n{\n    nNonOrthogonalCorrectors 0;\n}\n')
            run = 'laplacianFoam > log.solver 2>&1'
        else:
            write(d, '0/U', h('volVectorField', 'U', '0') + 'dimensions      [0 1 -1 0 0 0 0];\n\ninternalField   uniform (0 0 0);   // solid: no flow\n\nboundaryField\n{\n'
                  '    ".*"         { type noSlip; }\n    sides        { type zeroGradient; }\n    frontAndBack { type empty; }\n}\n')
            write(d, '0/p', h('volScalarField', 'p', '0') + 'dimensions      [0 2 -2 0 0 0 0];\n\ninternalField   uniform 0;\n\nboundaryField\n{\n    ".*"         { type zeroGradient; }\n    frontAndBack { type empty; }\n}\n')
            write(d, 'constant/physicalProperties', h('dictionary', 'physicalProperties', 'constant') + 'viscosityModel  constant;\n\nnu              1;      // not used\n')
            write(d, 'constant/momentumTransport', h('dictionary', 'momentumTransport', 'constant') + 'simulationType  laminar;\n')
            write(d, 'system/controlDict', h('dictionary', 'controlDict', 'system') + 'solver          functions;\nsubSolver       incompressibleFluid;\n\n' + common +
                  '\nfunctions\n{\n    #includeFunc scalarTransport(T, diffusivity=constant, D=1e-5)\n}\n')
            write(d, 'constant/fvModels', h('dictionary', 'fvModels', 'constant') + f'{src_note}\nheatSource\n{{\n    type            semiImplicitSource;\n    selectionMode   all;\n'
                  '    volumeMode      specific;\n    sources\n    {\n        T\n        {\n            explicit    0.625;\n            implicit    0;\n        }\n    }\n}\n')
            write(d, 'system/fvSolution', h('dictionary', 'fvSolution', 'system') + 'solvers\n{\n    T\n    {\n        solver          PBiCGStab;   // scalarTransport builds an asymmetric matrix\n        preconditioner  DILU;\n        tolerance       1e-14;\n        relTol          0;\n    }\n}\n\n'
                  'PIMPLE\n{\n    pRefCell        0;\n    pRefValue       0;\n}\n')
            run = 'foamRun > log.solver 2>&1'
        write(d, 'system/fvSchemes', h('dictionary', 'fvSchemes', 'system') + fs)
        script(d, 'Allrun', f'#!/bin/sh\n# {title} ({name}): q\'\'\' = 1e6 W/m3, k = 16, faces 300 / {T2} K, steady\ncd "${{0%/*}}" || exit 1\n'
               f'blockMesh > log.blockMesh 2>&1\ncheckMesh > log.checkMesh 2>&1\n{run}\ntouch case.foam\necho "done: $(ls -d [0-9]* | sort -g | tail -1)"\n')
        script(d, 'Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf [1-9]* constant/polyMesh postProcessing log.* case.foam\n')
        print('wrote', os.path.relpath(d, ROOT))

# ---------------- L4-P06 ----------------
title = 'Pulsatile channel flow (Womersley)'
tab = table(lambda t: math.cos(2 * math.pi * t), 2000, 0.005, True)
for fork in ('esi', 'foundation'):
    d = os.path.join(ROOT, f'cases/L4-P06/openfoam-{fork}/womersley')
    if os.path.isdir(d): shutil.rmtree(d)
    h = lambda c, o, l: hdr(c, o, l, fork, title)
    write(d, 'system/blockMeshDict', h('dictionary', 'blockMeshDict', 'system') + block(1, 80).replace('top    { type patch;', 'top    { type wall; '))
    pat = '    left         { type cyclic; }\n    right        { type cyclic; }\n    frontAndBack { type empty; }\n}\n'
    write(d, '0/U', h('volVectorField', 'U', '0') + 'dimensions      [0 1 -1 0 0 0 0];\n\ninternalField   uniform (0 0 0);   // at rest\n\nboundaryField\n{\n'
          '    plate        { type noSlip; }   // wall y = 0\n    top          { type noSlip; }   // wall y = 1 m\n' + pat)
    write(d, '0/p', h('volScalarField', 'p', '0') + 'dimensions      [0 2 -2 0 0 0 0];\n\ninternalField   uniform 0;\n\nboundaryField\n{\n'
          '    plate        { type zeroGradient; }\n    top          { type zeroGradient; }\n' + pat)
    if fork == 'esi':
        write(d, 'constant/transportProperties', h('dictionary', 'transportProperties', 'constant') + 'transportModel  Newtonian;\n\nnu              0.1;    // m2/s\n')
        write(d, 'constant/turbulenceProperties', h('dictionary', 'turbulenceProperties', 'constant') + 'simulationType  laminar;\n')
        write(d, 'system/fvOptions', h('dictionary', 'fvOptions', 'system') + '// Oscillating driving force per unit mass, G cos(2 pi t) with G = 1 m/s2 (= -dp/dx / rho)\n'
              'drivingForce\n{\n    type            vectorSemiImplicitSource;\n    selectionMode   all;\n    volumeMode      specific;\n    injectionRateSuSp\n    {\n'
              f'        U\n        {{\n            Su          table {tab};\n            Sp          0;\n        }}\n    }}\n}}\n')
        app = 'application     pimpleFoam;'
    else:
        write(d, 'constant/physicalProperties', h('dictionary', 'physicalProperties', 'constant') + 'viscosityModel  constant;\n\nnu              0.1;    // m2/s\n')
        write(d, 'constant/momentumTransport', h('dictionary', 'momentumTransport', 'constant') + 'simulationType  laminar;\n')
        write(d, 'constant/fvModels', h('dictionary', 'fvModels', 'constant') + '// Oscillating driving force per unit mass, G cos(2 pi t) with G = 1 m/s2 (= -dp/dx / rho)\n'
              'drivingForce\n{\n    type            semiImplicitSource;\n    selectionMode   all;\n    volumeMode      specific;\n    sources\n    {\n'
              f'        U\n        {{\n            explicit    table {tab};\n            implicit    0;\n        }}\n    }}\n}}\n')
        app = 'solver          incompressibleFluid;'
    write(d, 'system/controlDict', h('dictionary', 'controlDict', 'system') + f'{app}\n\nstartFrom       startTime;\nstartTime       0;\nstopAt          endTime;\nendTime         10;\n\n'
          'deltaT          0.00625;   // changed by the run script\n\nwriteControl    adjustableRunTime;\nwriteInterval   0.025;\npurgeWrite      0;\nwriteFormat     ascii;\n'
          'writePrecision  10;\nwriteCompression off;\ntimeFormat      general;\ntimePrecision   8;\nrunTimeModifiable false;\nadjustTimeStep  no;\n')
    write(d, 'system/fvSchemes', open(os.path.join(ROOT, 'cases/L1-P06/openfoam-esi/stokes2/system/fvSchemes')).read().split('FoamFile')[1].split('}\n\n', 1)[1].rsplit('// ****', 1)[0].strip() and
          h('dictionary', 'fvSchemes', 'system') + open(os.path.join(ROOT, 'cases/L1-P06/openfoam-esi/stokes2/system/fvSchemes')).read().split('FoamFile')[1].split('}\n\n', 1)[1].rsplit('// ****', 1)[0].rstrip() + '\n')
    src = open(os.path.join(ROOT, f'cases/L1-P06/openfoam-{fork}/stokes2/system/fvSolution')).read().split('FoamFile')[1].split('}\n\n', 1)[1].rsplit('// ****', 1)[0].rstrip()
    write(d, 'system/fvSolution', h('dictionary', 'fvSolution', 'system') + src.replace('PIMPLE\n{', 'PIMPLE\n{\n    pRefCell        0;\n    pRefValue       0;   // no fixed pressure anywhere') + '\n')
    run = 'pimpleFoam > log.solver 2>&1' if fork == 'esi' else 'foamRun > log.solver 2>&1'
    script(d, 'Allrun', f'#!/bin/sh\n# {title}: nu = 0.1 m2/s, body force cos(2 pi t) m/s2, 10 periods\ncd "${{0%/*}}" || exit 1\nblockMesh > log.blockMesh 2>&1\n'
           f'checkMesh > log.checkMesh 2>&1\n{run}\ntouch case.foam\necho "done: $(ls -d [0-9]* | sort -g | tail -1) s"\n')
    script(d, 'Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf [1-9]* 0.[0-9]* constant/polyMesh postProcessing log.* case.foam\n')
    print('wrote', os.path.relpath(d, ROOT))
