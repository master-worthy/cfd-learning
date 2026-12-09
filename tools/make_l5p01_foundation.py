#!/usr/bin/env python3
"""Write the L5-P01 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L5-P01/openfoam-foundation/damBreak.

ESI: interFoam (MULES, cAlpha 1). Foundation: foamRun -solver incompressibleVoF with div(phi,alpha) Gauss interfaceCompression
vanLeer 1 (the same compression), MULES nIter 5 (ESI nLimiterIter 5). Phases in constant/phaseProperties and
physicalProperties.<phase>. Same mesh, column, fluids, time-step limits and write times.
Usage (repository root): python3 tools/make_l5p01_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L5-P01/openfoam-esi/damBreak')
D = os.path.join(ROOT, 'cases/L5-P01/openfoam-foundation/damBreak')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')

if os.path.isdir(D): shutil.rmtree(D)
for rel in ('system/blockMeshDict', 'system/setFieldsDict', '0/U', '0/alpha.water.orig', '0/p_rgh', 'constant/g'):
    w(rel, fix(rd(rel)))
tp = fix(rd('constant/transportProperties'))
hdr = tp.split('phases')[0]
w('constant/phaseProperties', hdr.replace('object      transportProperties;', 'object      phaseProperties;') + 'phases          (water air);\n\nsigma           0.07;\n')
for ph in ('water', 'air'):
    m = re.search(ph + r'\s*\{[^}]*nu\s+([-\d.eE+]+);\s*rho\s+([-\d.eE+]+);', rd('constant/transportProperties'))
    w(f'constant/physicalProperties.{ph}', hdr.replace('object      transportProperties;', f'object      physicalProperties.{ph};') +
      f'viscosityModel  constant;\n\nnu              {m.group(1)};\n\nrho             {m.group(2)};\n')
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('system/controlDict')).replace('application     interFoam;', 'solver          incompressibleVoF;')
w('system/controlDict', s.replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;'))
s = fix(rd('system/fvSchemes')).replace('    div(phi,alpha)   Gauss vanLeer;\n    div(phirb,alpha) Gauss linear;\n',
                                         '    div(phi,alpha)   Gauss interfaceCompression vanLeer 1;   // ESI: vanLeer with cAlpha 1\n')
w('system/fvSchemes', s)
s = fix(rd('system/fvSolution'))
s = s.replace('        nAlphaCorr      2;\n        nAlphaSubCycles 1;\n        cAlpha          1;\n        MULESCorr       yes;\n        nLimiterIter    5;\n',
              '        nCorrectors     2;\n        nSubCycles      1;\n        MULESCorr       yes;\n        MULES           { nIter 5; }\n')
w('system/fvSolution', s)
w('Allrun', fix(rd('Allrun')).replace('interFoam > log.solver', 'foamRun > log.solver').replace('interFoam', 'foamRun (incompressibleVoF)'))
w('Allclean', fix(rd('Allclean')))
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
