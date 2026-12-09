#!/usr/bin/env python3
"""Write the L5-P04 Foundation (openfoam.org v13/v14) case from the ESI one: cases/L5-P04/openfoam-foundation/fluidisedBed.

ESI: twoPhaseEulerFoam. Foundation: foamRun -solver multiphaseEuler. Phase models in constant/phaseProperties, interfacial
momentum models (Wen-Yu drag, virtual mass 0.5) in constant/momentumTransfer, heat transfer in constant/heatTransfer,
pMin as a limitPressure fvConstraint, the particle pressure model (phasePressure) in momentumTransport.particles.
Same mesh, particles, water, inflow, initial bed, solver tolerances, time-step control and function objects.
Usage (repository root): python3 tools/make_l5p04_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESI = os.path.join(ROOT, 'cases/L5-P04/openfoam-esi/fluidisedBed')
D = os.path.join(ROOT, 'cases/L5-P04/openfoam-foundation/fluidisedBed')
def rd(rel): return open(os.path.join(ESI, rel)).read()
def w(rel, s):
    p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
def fix(s): return re.sub(r'\n    version     2\.0;', '', s).replace('OpenFOAM ESI', 'OpenFOAM Foundation (openfoam.org) v13/v14')
def hdr(obj, loc='constant'):
    h = fix(rd('constant/g')).split('FoamFile')[0]
    return h + f'FoamFile\n{{\n    format      ascii;\n    class       dictionary;\n    location    "{loc}";\n    object      {obj};\n}}\n// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n'
END = '\n// ************************************************************************* //\n'

if os.path.isdir(D): shutil.rmtree(D)
for f in os.listdir(os.path.join(ESI, '0.orig')):
    w('0.orig/' + f, fix(rd('0.orig/' + f)))
for rel in ('system/blockMeshDict', 'system/setFieldsDict', 'constant/g'):
    w(rel, fix(rd(rel)))
for ph in ('particles', 'water'):
    w(f'constant/physicalProperties.{ph}', fix(rd(f'constant/thermophysicalProperties.{ph}')).replace(f'thermophysicalProperties.{ph}', f'physicalProperties.{ph}').replace('Hf 0;', 'hf 0;'))
w('constant/momentumTransport.water', fix(rd('constant/turbulenceProperties.water')).replace('turbulenceProperties', 'momentumTransport'))
s = fix(rd('constant/turbulenceProperties.particles')).replace('turbulenceProperties', 'momentumTransport')
s = s.replace('RASModel        phasePressure;', 'model           phasePressure;').replace('        alphaMax        0.62;\n', '')
w('constant/momentumTransport.particles', s)
w('constant/phaseProperties', hdr('phaseProperties') + '''phases          (particles water);

particles
{
    type            purePhaseModel;
    diameterModel   constant;
    constantCoeffs  { d 1e-3; }
    alphaMax        0.62;
    residualAlpha   1e-6;
}

water
{
    type            purePhaseModel;
    diameterModel   none;
    residualAlpha   0;
}

blending
{
    default { type continuous; phase water; }       // water is always the continuous phase
}

surfaceTension
{
    particles_water { type constant; sigma 0; }
}
''' + END)
w('constant/momentumTransfer', hdr('momentumTransfer') + '''drag
{
    particles_dispersedIn_water { type WenYu; residualRe 1e-3; }
}

virtualMass
{
    particles_dispersedIn_water { type constantCoefficient; Cvm 0.5; }
}

lift {}
wallLubrication {}
turbulentDispersion {}
''' + END)
w('constant/heatTransfer', hdr('heatTransfer') + 'particles_dispersedIn_water { type RanzMarshall; residualAlpha 1e-3; }\n' + END)
w('system/fvConstraints', hdr('fvConstraints', 'system') + 'limitp { type limitPressure; min 1e4; }     // ESI: pMin 10000\n' + END)
s = fix(rd('system/controlDict')).replace('application     twoPhaseEulerFoam;', 'solver          multiphaseEuler;')
s = s.replace('libs            (fieldFunctionObjects);', 'libs            ("libfieldFunctionObjects.so");')
s = s.replace('        regionType      patch;\n        name            inlet;', '        select          patch;\n        patch           inlet;')
s = s.replace('        name            outlet;', '        patch           outlet;').replace('        regionType      all;\n', '        cellZone        all;\n')
w('system/controlDict', s)
s = fix(rd('system/fvSolution'))
s = s.replace('        nAlphaCorr      1;\n        nAlphaSubCycles 2;\n        smoothLimiter   0.1;\n', '        nCorrectors     1;\n        nSubCycles      2;\n')
s = s.replace('    nNonOrthogonalCorrectors 0;\n}', '    nNonOrthogonalCorrectors 0;\n    faceMomentum        no;\n    dragCorrection      no;\n}', 1)
w('system/fvSolution', s)
s = fix(rd('system/fvSchemes'))
a = s.index('divSchemes'); b = s.index('}', a) + 1
s = s[:a] + '''divSchemes
{
    default                         none;
    div(phi,alpha)                  Gauss vanLeer;
    div(phir,alpha)                 Gauss vanLeer;
    div(alphaRhoPhi,U)              Gauss limitedLinearV 1;
    div(phi,U)                      Gauss limitedLinearV 1;
    "div\\(alphaRhoPhi,(h|e)\\)"      Gauss limitedLinear 1;
    div(alphaRhoPhi,K)              Gauss limitedLinear 1;
    div(alphaRhoPhi,(p|rho))        Gauss limitedLinear 1;
    div((((alpha.water*rho.water)*nuEff.water)*dev2(T(grad(U.water))))) Gauss linear;
}''' + s[b:]
w('system/fvSchemes', s)
w('Allrun', '''#!/bin/sh
# L5-P04 liquid-fluidised bed, OpenFOAM Foundation: blockMesh, setFields, foamRun (multiphaseEuler).
cd "${0%/*}" || exit 1
rm -rf 0 && cp -r 0.orig 0
blockMesh > log.blockMesh 2>&1
setFields > log.setFields 2>&1
foamRun > log.solver 2>&1
touch case.foam
''')
w('Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0 constant/polyMesh [1-9]* 0.[0-9]* log.* case.foam postProcessing\n')
for f in ('Allrun', 'Allclean'): os.chmod(os.path.join(D, f), 0o755)
print('wrote', os.path.relpath(D, ROOT))
