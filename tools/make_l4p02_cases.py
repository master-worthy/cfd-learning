#!/usr/bin/env python3
"""Write the L4-P02 OpenFOAM case: Sod shock tube, rhoCentralFoam (ESI).

Non-dimensional Sod data in SI form: tube 0 <= x <= 1 m, diaphragm at x = 0.5 m, left (rho, u, p) = (1, 0, 1),
right (0.125, 0, 0.1), gamma = 1.4, end time 0.2 s. The gas constant is set to R = 1 J/(kg K) (molWeight = 1000 R_universal
= 8314.47 kg/kmol, as OpenFOAM ESI stores 1000 R_universal), so T = p/rho: T_left = 1 K, T_right = 0.8 K; Cp = gamma R/(gamma - 1) = 3.5. Inviscid (mu = 0).
Usage (repository root): python tools/make_l4p02_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L4-P02/openfoam-esi/sod')
NX = 400
TITLE = 'Sod shock tube - CFD Learning (MWI), L4-P02'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = f'''scale 1;

vertices ( (0 0 0) (1 0 0) (1 0.01 0) (0 0.01 0)  (0 0 0.01) (1 0 0.01) (1 0.01 0.01) (0 0.01 0.01) );

blocks   ( hex (0 1 2 3 4 5 6 7) ({NX} 1 1) simpleGrading (1 1 1) );

boundary
(
    ends  {{ type patch; faces ( (0 4 7 3) (1 2 6 5) ); }}   // closed ends do not matter before t = 0.2: the waves do not reach them
    sides {{ type empty; faces ( (0 3 2 1) (4 5 6 7) (0 1 5 4) (3 7 6 2) ); }}
);
'''


def fld(dims, init, ends):
    return f'''dimensions      {dims};

internalField   uniform {init};

boundaryField
{{
    ends  {{ {ends} }}
    sides {{ type empty; }}
}}
'''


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
    specie         { molWeight 8314.47; }   // so R = RR/molWeight = 1 J/(kg K) to 8 digits, and T = p / rho
    thermodynamics { Cp 3.5; Hf 0; }            // gamma = Cp/(Cp - R) = 1.4
    transport      { mu 0; Pr 1; }              // inviscid (Euler equations)
}
'''

SETF = '''defaultFieldValues
(
    volVectorFieldValue U (0 0 0)
    volScalarFieldValue T 1
    volScalarFieldValue p 1
);

regions
(
    boxToCell
    {
        box (0.5 -1 -1) (2 1 1);
        fieldValues ( volScalarFieldValue T 0.8  volScalarFieldValue p 0.1 );
    }
);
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

SOLUTION = '''solvers
{
    "(rho|rhoU|rhoE)" { solver diagonal; }
    U { solver smoothSolver; smoother GaussSeidel; nSweeps 2; tolerance 1e-09; relTol 0.01; }
    e { $U; tolerance 1e-10; relTol 0; }
}
'''

CONTROL = '''application     rhoCentralFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         0.2;
deltaT          1e-5;
writeControl    adjustable;
writeInterval   0.05;
purgeWrite      0;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
adjustTimeStep  yes;
maxCo           0.1;     // 0.2 gives visible oscillations behind the shock on fine meshes (see the Solution tab)
maxDeltaT       1;

functions
{
    line
    {
        type            sets;
        libs            (sampling);
        writeControl    writeTime;
        interpolationScheme cell;
        setFormat       raw;
        fields          (rho U p T);
        sets { centreline { type midPoint; axis x; start (0 0.005 0.005); end (1 0.005 0.005); } }
    }
}
'''

ALLRUN = '''#!/bin/sh
# L4-P02 Sod shock tube, OpenFOAM ESI: rhoCentralFoam (Kurganov central scheme, vanLeer reconstruction).
cd "${0%/*}" || exit 1
cp -r 0.orig 0 2>/dev/null || true
blockMesh > log.blockMesh 2>&1
setFields > log.setFields 2>&1
rhoCentralFoam > log.solver 2>&1
touch case.foam
ls postProcessing/line
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0.orig/U', h('volVectorField', '0', 'U') + fld('[0 1 -1 0 0 0 0]', '(0 0 0)', 'type zeroGradient;') + END)
    write(f'{d}/0.orig/p', h('volScalarField', '0', 'p') + fld('[1 -1 -2 0 0 0 0]', '1', 'type zeroGradient;') + END)
    write(f'{d}/0.orig/T', h('volScalarField', '0', 'T') + fld('[0 0 0 1 0 0 0]', '1', 'type zeroGradient;') + END)
    write(f'{d}/constant/thermophysicalProperties', h('dictionary', 'constant', 'thermophysicalProperties') + THERMO + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/system/setFieldsDict', h('dictionary', 'system', 'setFieldsDict') + SETF + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + SCHEMES + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + SOLUTION + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf 0 constant/polyMesh postProcessing 0.[0-9]* log.* case.foam\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L4-P02 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
