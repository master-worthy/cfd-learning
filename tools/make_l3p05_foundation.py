#!/usr/bin/env python3
"""Write the L3-P05 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L3-P05/openfoam-foundation/enclosure.

ESI: buoyantSimpleFoam with fvDOM, fluid at rest (g = 0). Foundation: foamRun -solver fluid with PIMPLE { flow no; }
(no flow solved, energy only) and the radiation fvModel (constant/fvModels) with the same fvDOM settings. Walls are black
(greyDiffusiveRadiation, emissivity 1) and the medium is transparent. Same mesh, temperatures, ray settings and tolerances.
Usage (repository root): python3 tools/make_l3p05_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L3-P05/openfoam-esi/enclosure')
D = os.path.join(ROOT, 'cases/L3-P05/openfoam-foundation/enclosure')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s):
    s = re.sub(r'\n    version     2\.0;', '', s)
    return s.replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14').replace('ESI v2412', 'Foundation v13')

if os.path.isdir(D): shutil.rmtree(D)
os.makedirs(D)
for rel in ('system/blockMeshDict', '0/T', '0/U', '0/p', '0/p_rgh', 'constant/g'):
    w(rel, fix(rd(rel)))
s = fix(rd('0/IDefault')).replace('{ type greyDiffusiveRadiation; value uniform 0; }',
                                  '{ type greyDiffusiveRadiation; emissivityMode lookup; emissivity uniform 1; value uniform 0; }')
w('0/IDefault', s)
s = fix(rd('constant/thermophysicalProperties')).replace('object      thermophysicalProperties;', 'object      physicalProperties;')
s = s.replace('pRef            100000;\n\n', '').replace('Hf 0;', 'hf 0;')
w('constant/physicalProperties', s)
w('constant/pRef', fix(rd('constant/g')).replace('uniformDimensionedVectorField', 'uniformDimensionedScalarField')
  .replace('object      g;', 'object      pRef;').split('dimensions')[0] + 'dimensions      [1 -1 -2 0 0 0 0];\nvalue           1e5;\n')
w('constant/momentumTransport', fix(rd('constant/turbulenceProperties')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('constant/radiationProperties'))
s = s.replace('absorptionEmissionModel constantAbsorptionEmission;', 'absorptionEmissionModel constant;')
s = re.sub(r'constantAbsorptionEmissionCoeffs\s*\{[^}]*\}', 'constantCoeffs\n{\n    absorptivity    0;      // transparent medium\n    emissivity      0;\n    E               0;\n}', s)
w('constant/radiationProperties', s)
w('constant/fvModels', fix(rd('constant/g')).replace('uniformDimensionedVectorField', 'dictionary').replace('object      g;', 'object      fvModels;')
  .split('dimensions')[0] + 'radiation\n{\n    type    radiation;\n    libs    ("libradiationModels.so");\n}\n')
s = fix(rd('system/controlDict')).replace('application     buoyantSimpleFoam;', 'solver          fluid;')
w('system/controlDict', s)
s = fix(rd('system/fvSolution'))
s = s.replace('    Ii      {', '    "rho.*" { solver diagonal; }\n    "Ii.*"  {')
s = re.sub(r'SIMPLE\s*\{[^}]*\}', 'PIMPLE\n{\n    flow            no;     // fluid at rest: no flow is solved, only the energy equation with radiation\n    momentumPredictor no;\n}', s)
s = s.replace('fields    { rho 1.0; p_rgh 0.7; }\n    ', '')
w('system/fvSolution', s)
s = fix(rd('system/fvSchemes'))
w('system/fvSchemes', s)
w('Allrun', '''#!/bin/sh
# L3-P05 radiation in a square enclosure, OpenFOAM Foundation: blockMesh, foamRun (fluid module, flow no) with fvDOM.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1
foamRun > log.solver 2>&1
foamPostProcess -func writeCellCentres -latestTime > log.cc 2>&1
touch case.foam
echo "wall radiative flux: field qr in the last time directory (negative = absorbed by the wall); tools/plot_l3p05.py"
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* log.* case.foam postProcessing\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
