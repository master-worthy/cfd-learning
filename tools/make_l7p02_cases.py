#!/usr/bin/env python3
"""Write the L7-P02 OpenFOAM cases (ESI and Foundation) from the L4-P01 cylinder cases (same DFG channel and mesh).
DFG 2D-1 (steady, Re = 20): parabolic inflow, maximum 0.3 m/s (mean 0.2), nu = 0.001. The cylinder is moved up and back
by mesh smoothing, y_c(t) = 0.2 + h sin^2(pi t / 2) for t <= 2 s (h = 0.05 m, one radius), then held at the benchmark
position until the flow is steady again (t = 20 s). The steady drag, lift and pressure difference must return to the
DFG 2D-1 values whatever the smoothing method; the methods differ in the mesh quality at the highest position (t = 1 s)
and in whether the mesh returns to the original one.
Usage (repository root): python3 tools/make_l7p02_cases.py   (variants are set by tools/run_l7p02.sh)
"""
import math, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = 0.05
END = '\n// ************************************************************************* //\n'
TAB = '\n'.join(f'            ({2*k/100:.4f} (0 {H*math.sin(math.pi*k/100)**2:.10f} 0))' for k in range(101)) + '\n            (100 (0 0 0))'
for fl in ('esi', 'foundation'):
    src = os.path.join(ROOT, f'cases/L4-P01/openfoam-{fl}/cylinder')
    D = os.path.join(ROOT, f'cases/L7-P02/openfoam-{fl}/movingCylinder')
    if os.path.isdir(D): shutil.rmtree(D)
    shutil.copytree(src, D, ignore=shutil.ignore_patterns('log.*', 'postProcessing', 'case.foam'))
    for root, _, fs in os.walk(D):
        for f in fs:
            p = os.path.join(root, f); s = open(p).read()
            s = s.replace('Cylinder in a channel, Re = 100 (DFG 2D-2) - CFD Learning (MWI), L4-P01', 'Cylinder moved by mesh smoothing, DFG 2D-1 (Re = 20) - CFD Learning (MWI), L7-P02')
            s = s.replace('L4-P01', 'L7-P02')
            open(p, 'w').write(s)
    hd = open(os.path.join(D, 'system/controlDict')).read().split('application')[0].split('solver ')[0]
    hd = re.sub(r'object\s+controlDict;', 'object      {obj};', hd).replace('location    "system";', 'location    "{loc}";').replace('class       dictionary;', 'class       {cls};')
    H_ = lambda cls, loc, obj: hd.replace('{obj}', obj).replace('{loc}', loc).replace('{cls}', cls)
    # inflow: maximum 0.3 instead of 1.5
    for rel in ('system/setExprBoundaryFieldsDict', '0/U'):
        p = os.path.join(D, rel)
        if os.path.exists(p):
            s = open(p).read().replace('4*1.5*pos()', '4*0.3*pos()').replace('maximum 1.5, mean 1.0', 'maximum 0.3, mean 0.2')
            s = s.replace('(14.6341463415 0 0) (-35.6930398572 0 0)', f'({4*0.3/0.41:.10g} 0 0) ({-4*0.3/0.41**2:.10g} 0 0)').replace('Um = 1.5, H = 0.41: maximum 0.3, mean 0.2', 'Um = 0.3, H = 0.41: maximum 0.3, mean 0.2')
            open(p, 'w').write(s)
    c = open(os.path.join(D, 'system/controlDict')).read()
    a = open(os.path.join(D, 'Allrun')).read().replace('Re = 100 (DFG 2D-2)', 'DFG 2D-1 (Re = 20), cylinder moved by mesh smoothing').replace('t = 10 s', 't = 20 s')
    open(os.path.join(D, 'Allrun'), 'w').write(a)
    c = re.sub(r'endTime\s+[^;]+;', 'endTime         20;', c)
    c = re.sub(r'writeInterval\s+1;\npurgeWrite\s+2;', 'writeInterval   1;\npurgeWrite      0;', c)
    c = c.replace('magUInf         1;          // mean inflow velocity', 'magUInf         0.2;        // mean inflow velocity (DFG 2D-1)')
    c = re.sub(r'writeFormat\s+binary;', 'writeFormat     ascii;', c)
    open(os.path.join(D, 'system/controlDict'), 'w').write(c)
    # mesh motion
    if fl == 'esi':
        dm = 'dynamicFvMesh   dynamicMotionSolverFvMesh;\nmotionSolverLibs (fvMotionSolvers);\nmotionSolver    displacementLaplacian;\ndisplacementLaplacianCoeffs\n{\n    diffusivity  uniform;   // tools/run_l7p02.sh: inverseDistance (cylinder), quadratic inverseDistance (cylinder), or displacementSBRStress\n}\n'
    else:
        dm = 'mover\n{\n    type            motionSolver;\n    libs            ("libfvMotionSolvers.so");\n    motionSolver    displacementLaplacian;\n    diffusivity     uniform;   // tools/run_l7p02.sh varies it\n}\n'
    open(os.path.join(D, 'constant/dynamicMeshDict'), 'w').write(H_('dictionary', 'constant', 'dynamicMeshDict') + dm + END)
    pd = f'''dimensions      [0 1 0 0 0 0 0];
internalField   uniform (0 0 0);
boundaryField
{{
    cylinder
    {{
        type            uniformFixedValue;   // y_c - 0.2 = 0.05 sin^2(pi t / 2) for t <= 2 s, then 0
        uniformValue    table
        (
{TAB}
        );
        value           uniform (0 0 0);
    }}
    "(inlet|outlet|walls)" {{ type fixedValue; value uniform (0 0 0); }}
    frontAndBack {{ type empty; }}
}}
'''
    open(os.path.join(D, '0/pointDisplacement'), 'w').write(H_('pointVectorField', '0', 'pointDisplacement') + pd + END)
    u = open(os.path.join(D, '0/U')).read().replace('cylinder     { type noSlip; }', 'cylinder     { type movingWallVelocity; value uniform (0 0 0); }')
    open(os.path.join(D, '0/U'), 'w').write(u)
    s = open(os.path.join(D, 'system/fvSolution')).read()
    s = s.replace('solvers\n{', 'solvers\n{\n    "cellDisplacement.*" { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0; }\n    "cellMotionU.*" { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0; }\n    "pcorr.*" { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0; }', 1)
    extra = '    correctPhi       yes;\n    moveMeshOuterCorrectors yes;\n' + ('    correctMeshPhi   yes;\n' if fl == 'foundation' else '')
    s = s.replace('    momentumPredictor yes;\n', '    momentumPredictor yes;\n' + extra, 1)
    s = s.replace('nOuterCorrectors 1;', 'nOuterCorrectors 2;     // 1 is unstable on the 16 800-cell mesh with mesh motion (blew up at t = 1.03 s)')
    open(os.path.join(D, 'system/fvSolution'), 'w').write(s)
    print('wrote', D)
