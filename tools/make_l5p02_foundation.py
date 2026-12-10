#!/usr/bin/env python3
"""Write the L5-P02 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L5-P02/openfoam-foundation/bubble.

ESI: interFoam, initial circle by setAlphaField, int(alpha y) and int(alpha v) by exprField function objects. Foundation has
neither, so: tools/l5p02_foundation_init.py writes 0/alpha.bubble (cell area fraction of the circle, 20 x 20 sub-samples per
cell, the same as an exact cut to about 1e-4) . volFieldValue gives A and int(alpha U) every time step;
int(alpha y) is integrated in time from int(alpha v) (exact for the conservative alpha transport) by the run script. Solver: foamRun -solver incompressibleVoF with interfaceCompression vanLeer 1.
Same mesh, fluids, surface tension, time-step limits and write times.
Usage (repository root): python3 tools/make_l5p02_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L5-P02/openfoam-esi/bubble')
D = os.path.join(ROOT, 'cases/L5-P02/openfoam-foundation/bubble')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', '0/U', '0/p_rgh', 'constant/g'):
    w(rel, fix(rd(rel)))
w('0/alpha.bubble.orig', fix(rd('0/alpha.bubble')))
tpr = rd('constant/transportProperties'); hdr = fix(tpr).split('phases')[0]
w('constant/phaseProperties', hdr.replace('object      transportProperties;', 'object      phaseProperties;') +
  'phases          (bubble liquid);\n\nsigma           ' + re.search(r'sigma\s+([-\d.eE+]+);', tpr).group(1) + ';\n')
for ph in ('bubble', 'liquid'):
    m = re.search(r'\n' + ph + r'\b[^{]*\{[^}]*?nu\s+([-\d.eE+]+);[^}]*?rho\s+([-\d.eE+]+);', tpr)
    w(f'constant/physicalProperties.{ph}', hdr.replace('object      transportProperties;', f'object      physicalProperties.{ph};') +
      f'viscosityModel  constant;\n\nnu              {m.group(1)};\n\nrho             {m.group(2)};\n')
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     interFoam;', 'solver          incompressibleVoF;').replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;')
s = s[:s.index('functions')] + '''functions
{
    // ESI's exprField + volFieldValue are not in openfoam.org. A = int(alpha) dV and int(alpha U) dV every time step;
    // int(alpha y) dV follows from d/dt int(alpha y) dV = int(alpha v) dV (tools/run_l5p02_foundation.sh integrates it
    // and checks it against the fields written every 0.02)
    bubble
    {
        type            volFieldValue;
        libs            ("libfieldFunctionObjects.so");
        writeControl    timeStep;
        writeFields     false;
        log             false;
        cellZone        all;
        operation       volIntegrate;
        fields          (alpha.bubble);                 // area x depth
    }
    bubbleMoments
    {
        type            volFieldValue;
        libs            ("libfieldFunctionObjects.so");
        writeControl    timeStep;
        writeFields     false;
        log             false;
        cellZone        all;
        operation       volIntegrate;                   // weighted by weightField
        weightField     alpha.bubble;
        fields          (U);                            // int(alpha U) dV (x depth)
    }
}

// ************************************************************************* //
'''
w('system/controlDict', s)
s = fix(rd('system/fvSchemes')).replace('    div(phi,alpha)   Gauss vanLeer;\n    div(phirb,alpha) Gauss linear;\n',
                                         '    div(phi,alpha)   Gauss interfaceCompression vanLeer 1;   // ESI: vanLeer with cAlpha 1\n')
w('system/fvSchemes', s)
s = fix(rd('system/fvSolution'))
s = re.sub(r'        nAlphaCorr      2;\n        nAlphaSubCycles 1;\n        cAlpha          1;\n        MULESCorr       yes;\n        nLimiterIter    5;\n',
           '        nCorrectors     2;\n        nSubCycles      1;\n        MULESCorr       yes;\n        MULES           { nIter 5; }\n', s)
w('system/fvSolution', s)
w('Allrun', '''#!/bin/sh
# L5-P02 rising bubble, OpenFOAM Foundation: blockMesh, initial circle (tools/l5p02_foundation_init.py), foamRun (incompressibleVoF).
cd "${0%/*}" || exit 1
if [ ! -d constant/polyMesh ]; then
    blockMesh > log.blockMesh 2>&1
    checkMesh > log.checkMesh 2>&1
    init=${L5P02_INIT:-../l5p02_foundation_init.py}            # next to the case in the download zip
    [ -f "$init" ] || init=../../../../tools/l5p02_foundation_init.py   # repository layout
    python3 "$init" . > log.init 2>&1
fi
foamRun >> log.solver 2>&1
touch case.foam
echo "area, int(alpha y), int(alpha U): postProcessing/bubble*/0/volFieldValue.dat"
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* 0.[0-9]* 0/alpha.bubble log.* case.foam postProcessing\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
