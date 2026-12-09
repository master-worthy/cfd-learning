#!/usr/bin/env python3
"""Write the L5-P03 OpenFOAM case: one small glass sphere released from rest in still water, icoUncoupledKinematicParcelFoam (ESI).

d = 10 um, rho_p = 2500 kg/m3, water rho = 1000 kg/m3, mu = 1e-3 Pa s, g = 9.81 m/s2 (-y).
Stokes relaxation time tau = rho_p d^2/(18 mu) = 1.389e-5 s; terminal velocity v_t = (1 - rho/rho_p) g tau = 8.175e-5 m/s; Re_p = 8e-4.
The fluid is at rest and is not solved for (one-way, uncoupled); a one-cell box holds the particle. End time 1e-4 s (7.2 tau).
The case runs with deltaT = 1e-6 s (tau/14); tools/run_l5p03.sh varies deltaT and the integration scheme.
Usage (repository root): python tools/make_l5p03_cases.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_p02_cases import head, END, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cases/L5-P03/openfoam-esi/settling')
TITLE = 'Particle settling in Stokes flow - CFD Learning (MWI), L5-P03'


def h(cls, loc, obj):
    return head('esi', cls, loc, obj).replace('Plane Couette and Poiseuille channel - CFD Learning (MWI), L1-P02', TITLE)


BM = '''scale 0.001;    // a 1 mm box: the particle moves less than 10 nm in 1e-4 s

vertices ( (0 0 0) (1 0 0) (1 1 0) (0 1 0)  (0 0 1) (1 0 1) (1 1 1) (0 1 1) );

blocks   ( hex (0 1 2 3 4 5 6 7) (1 1 1) simpleGrading (1 1 1) );

boundary
(
    walls { type wall; faces ( (0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7) ); }
);
'''

CLOUD = '''solution
{
    active          true;
    coupled         false;      // one-way: the particle does not act on the water
    transient       yes;
    cellValueSourceCorrection off;
    maxCo           1;

    interpolationSchemes { rho cell; U cell; mu cell; }

    integrationSchemes
    {
        U               analytical;     // or Euler: see the Solution tab
    }
}

constantProperties
{
    rho0            2500;
}

subModels
{
    particleForces
    {
        sphereDrag;     // Cd = 24/Re (1 + Re^(2/3)/6): Stokes drag times 1.0015 at this Re
        gravity;        // includes buoyancy: m g (1 - rho/rho_p)
    }

    injectionModels
    {
        release
        {
            type            manualInjection;
            massTotal       0;
            parcelBasisType fixed;
            nParticle       1;
            SOI             0;
            positionsFile   "kinematicCloudPositions";
            U0              (0 0 0);
            sizeDistribution
            {
                type        fixedValue;
                fixedValueDistribution { value 1e-5; }
            }
        }
    }

    dispersionModel          none;
    patchInteractionModel    standardWallInteraction;
    standardWallInteractionCoeffs { type rebound; }
    surfaceFilmModel         none;
    stochasticCollisionModel none;
    collisionModel           none;
}

cloudFunctions {}
'''

CONTROL = '''application     icoUncoupledKinematicParcelFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         1e-4;
deltaT          1e-6;
writeControl    timeStep;
writeInterval   1;
purgeWrite      0;
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   10;
runTimeModifiable true;
'''

ALLRUN = '''#!/bin/sh
# L5-P03 one sphere settling from rest in still water, OpenFOAM ESI: icoUncoupledKinematicParcelFoam.
cd "${0%/*}" || exit 1
blockMesh > log.blockMesh 2>&1
icoUncoupledKinematicParcelFoam > log.solver 2>&1
# particle velocity at each written time: <time>/lagrangian/kinematicCloud/U
ls -d [0-9]*/lagrangian/kinematicCloud/U | wc -l
'''


def main():
    d = OUT
    write(f'{d}/system/blockMeshDict', h('dictionary', 'system', 'blockMeshDict') + BM + END)
    write(f'{d}/0/U', h('volVectorField', '0', 'U') + 'dimensions      [0 1 -1 0 0 0 0];\n\ninternalField   uniform (0 0 0);\n\nboundaryField\n{\n    walls { type noSlip; }\n}\n' + END)
    write(f'{d}/constant/g', h('uniformDimensionedVectorField', 'constant', 'g') + 'dimensions      [0 1 -2 0 0 0 0];\nvalue           (0 -9.81 0);\n' + END)
    write(f'{d}/constant/transportProperties', h('dictionary', 'constant', 'transportProperties') + 'rhoInf          1000;     // water density\n\ntransportModel  Newtonian;\n\nnu              1e-06;    // mu = 1e-3 Pa s\n' + END)
    write(f'{d}/constant/turbulenceProperties', h('dictionary', 'constant', 'turbulenceProperties') + 'simulationType  laminar;\n' + END)
    write(f'{d}/constant/kinematicCloudProperties', h('dictionary', 'constant', 'kinematicCloudProperties') + CLOUD + END)
    write(f'{d}/constant/kinematicCloudPositions', h('vectorField', 'constant', 'kinematicCloudPositions') + '(\n    (0.0005 0.0005 0.0005)\n)\n' + END)
    write(f'{d}/system/fvSchemes', h('dictionary', 'system', 'fvSchemes') + 'ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\ndivSchemes { default none; }\nlaplacianSchemes { default Gauss linear corrected; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n' + END)
    write(f'{d}/system/fvSolution', h('dictionary', 'system', 'fvSolution') + 'solvers {}\n' + END)
    write(f'{d}/system/controlDict', h('dictionary', 'system', 'controlDict') + CONTROL + END)
    write(f'{d}/Allrun', ALLRUN); os.chmod(f'{d}/Allrun', 0o755)
    write(f'{d}/Allclean', '#!/bin/sh\ncd "${0%/*}" || exit 1\nrm -rf constant/polyMesh [1-9]* 0.[0-9]* log.*\n'); os.chmod(f'{d}/Allclean', 0o755)
    print('wrote cases/L5-P03 (OpenFOAM ESI)')


if __name__ == '__main__':
    main()
