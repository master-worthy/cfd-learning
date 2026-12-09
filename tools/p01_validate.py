#!/usr/bin/env python3
"""Compare OpenFOAM sampleLines output with Ghia (and Botella at Re 1000) at Ghia's stations, and run the GCI
on the run's key quantities. Writes data/validation_<tag>.csv and data/key_quantities_<tag>.csv.
Usage: python tools/p01_validate.py cases/L1-P01/runs/esi-v2412"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'src/content/problems/L1/P01-lid-driven-cavity/data')
run = sys.argv[1]; tag = os.path.basename(run.rstrip('/'))

def ref(Re):
    with open(os.path.join(DATA, f'centreline_reference_Re{Re}.csv')) as fh:
        return list(csv.DictReader(l for l in fh if not l.startswith('#')))

def xy(path):
    a = np.loadtxt(path); return a[:, 0], a[:, 1], a[:, 2]

rows = []
for N in (64, 128, 256):
    row = {'mesh': N}
    for Re in (100, 1000):
        d = os.path.join(run, f'Re{Re}_N{N}')
        yv, uv, _ = xy(os.path.join(d, 'centreline_vertical_U.xy'))
        xh, _, vh = xy(os.path.join(d, 'centreline_horizontal_U.xy'))
        R = [r for r in ref(Re) if 0 < float(r['y']) < 1]
        Rv = [r for r in ref(Re) if 0 < float(r['x']) < 1]
        du = max(abs(np.interp(float(r['y']), yv, uv) - float(r['u_Ghia'])) for r in R)
        dv = max(abs(np.interp(float(r['x']), xh, vh) - float(r['v_Ghia'])) for r in Rv)
        row[f'Re{Re}_u'], row[f'Re{Re}_v'] = du, dv
        if Re == 1000:
            row['Re1000_u_Botella'] = max(abs(np.interp(float(r['y']), yv, uv) - float(r['u_Botella_Peyret'])) for r in R if r['u_Botella_Peyret'])
            row['Re1000_v_Botella'] = max(abs(np.interp(float(r['x']), xh, vh) - float(r['v_Botella_Peyret'])) for r in Rv if r['v_Botella_Peyret'])
    rows.append(row)
out = os.path.join(DATA, f'validation_{tag}.csv')
with open(out, 'w') as fh:
    fh.write(f'# Max |delta| over Ghia\'s 15 interior stations: OpenFOAM {tag} sampleLines (201 points, cellPoint) interpolated to the stations. Botella columns: Re = 1000 against Botella & Peyret.\n')
    fh.write('mesh,Re100_u,Re100_v,Re1000_u,Re1000_v,Re1000_u_Botella,Re1000_v_Botella\n')
    for r in rows:
        fh.write(f"{r['mesh']},{r['Re100_u']:.4f},{r['Re100_v']:.4f},{r['Re1000_u']:.4f},{r['Re1000_v']:.4f},{r['Re1000_u_Botella']:.4f},{r['Re1000_v_Botella']:.4f}\n")
print(open(out).read())
# GCI on the run's key quantities
with open(os.path.join(DATA, f'run_{tag}.csv')) as fh:
    K = {(int(r['Re']), int(r['N'])): r for r in csv.DictReader(l for l in fh if not l.startswith('#'))}
out2 = os.path.join(DATA, f'key_quantities_{tag}.csv')
with open(out2, 'w') as fh:
    fh.write(f'# OpenFOAM {tag} results on uniform N x N meshes (tools/run_p01.sh + tools/p01_run_figures.py), GCI by tools/gci_celik2008.py (r = 2, Fs = 1.25).\n')
    fh.write('Re,quantity,OpenFOAM_64,OpenFOAM_128,OpenFOAM_256,Richardson_extrapolated,observed_order_p,GCI_fine_percent\n')
    for Re in (100, 1000):
        for q in ('psi_min', 'u_min', 'v_max', 'v_min'):
            f3, f2, f1 = (float(K[(Re, N)][q]) for N in (64, 128, 256))
            g = gci(f1, f2, f3)
            fh.write(f"{Re},{q},{f3:.6f},{f2:.6f},{f1:.6f},{g['fext']:.6f},{g['p']:.2f},{100*g['gci']:.3f}\n")
print(open(out2).read())
