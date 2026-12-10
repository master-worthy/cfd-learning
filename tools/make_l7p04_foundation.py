#!/usr/bin/env python3
"""Write the L7-P04 Foundation (openfoam.org v13/v14) cases from the ESI ones: cases/L7-P04/openfoam-foundation/<case>.
Same mesh, piston table, thermophysics, schemes and outputs; foamRun with the 'fluid' solver module and the fvMeshMover
'mover { type motionSolver; ... }'.
Usage (repository root): python3 tools/make_l7p04_foundation.py
"""
import os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = '\n// ************************************************************************* //\n'
for case in ('slowPiston', 'shockPiston'):
    ESI = os.path.join(ROOT, 'cases/L7-P04/openfoam-esi', case)
    D = os.path.join(ROOT, 'cases/L7-P04/openfoam-foundation', case)
    rd = lambda rel: re.sub(r'\n    version     2\.0;', '', open(os.path.join(ESI, rel)).read())
    def w(rel, s):
        p = os.path.join(D, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(s)
    if os.path.isdir(D): shutil.rmtree(D)
    for rel in ('system/blockMeshDict', '0/U', '0/p', '0/T', '0/pointDisplacement'):
        w(rel, rd(rel))
    w('constant/physicalProperties', rd('constant/thermophysicalProperties').replace('object      thermophysicalProperties', 'object      physicalProperties'))
    w('constant/momentumTransport', rd('constant/turbulenceProperties').replace('object      turbulenceProperties', 'object      momentumTransport'))
    head = rd('constant/dynamicMeshDict').split('dynamicFvMesh')[0]
    w('constant/dynamicMeshDict', head + 'mover\n{\n    type            motionSolver;\n    libs            ("libfvMotionSolvers.so");\n    motionSolver    displacementLaplacian;\n    diffusivity     uniform;\n}\n' + END)
    s = rd('system/fvSchemes').replace('    div(meshPhi,p)  Gauss linear;\n', '    div(phi,(p|rho)) Gauss vanLeer;\n')
    w('system/fvSchemes', s)
    s = rd('system/fvSolution').replace('    "rho.*"     { solver diagonal; }', '    "rho.*"     { solver PCG; preconditioner DIC; tolerance 1e-15; relTol 0; }')
    s = s.replace('    moveMeshOuterCorrectors yes;\n', '    moveMeshOuterCorrectors yes;\n    correctPhi          no;\n    correctMeshPhi      no;\n')
    w('system/fvSolution', s)
    c = rd('system/controlDict').replace('application     rhoPimpleFoam;', 'solver          fluid;').replace('writeControl    adjustable;', 'writeControl    adjustableRunTime;')
    c = c.replace('libs            (fieldFunctionObjects);', 'libs            ("libfieldFunctionObjects.so");')
    c = c.replace('        regionType      all;\n', '        cellZone        all;\n')
    c = c.replace('        regionType      patch;\n        name            piston;', '        select          patch;\n        patch           piston;')
    w('system/controlDict', c)
    w('Allrun', open(os.path.join(ESI, 'Allrun')).read().replace('OpenFOAM ESI', 'OpenFOAM Foundation (v13/v14)').replace('rhoPimpleFoam > log.solver', 'foamRun > log.solver').replace('rhoPimpleFoam with', 'foamRun (fluid) with'))
    w('Allclean', open(os.path.join(ESI, 'Allclean')).read())
    print('wrote', D)
