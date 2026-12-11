#!/usr/bin/env python3
"""L7-P12: torque on the rotating inner cylinder of the eccentric bearing against the exact Stokes solution (Wannier 1950).
Reads cases/L7-P12/runs/<flavour>/<run>/forces.dat (ESI: moment.dat z column; Foundation: forces.dat, pressure + viscous).
Usage (repository root): python3 tools/l7p12_summary.py
"""
import os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); from wannier_exact import inner_torque
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P12-sliding-vs-mrf')
R1, R2, E, DZ, OM, NU = 0.02, 0.04, 0.01, 0.01, 1.0, 0.01
TEX = NU * inner_torque(R1, R2, E, OM * R1)          # N m per metre, rho = 1
RUNS = [('wall', 'static mesh · rotating wall'), ('mrf', 'static mesh · MRF zone'), ('sliding', 'rotor ring turns · sliding interface'),
        ('wallN2', 'rotating wall · 4 times the cells'), ('slidingN2', 'sliding · 4 times the cells')]
num = lambda s: [float(x) for x in re.findall(r'[-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?', s)]
def torque(p, fl):
    rows = [num(l) for l in open(p) if l.strip() and not l.startswith('#')]
    rows = [r for r in rows if len(r) >= 4]
    if fl.startswith('esi'): return rows[-1][0], rows[-1][3] / DZ
    return rows[-1][0], (rows[-1][9] + rows[-1][12]) / DZ
os.makedirs(PAGE + '/data', exist_ok=True)
print(f'exact torque {TEX:.6e} N m/m')
for fl in ('esi-v2412', 'foundation-v13'):
    out = ['run,set-up,end (iterations or s),torque (N m/m),error %']
    for n, desc in RUNS:
        p = os.path.join(ROOT, 'cases/L7-P12/runs', fl, n, 'forces.dat')
        if not os.path.exists(p): continue
        t, T = torque(p, fl)
        out.append(f'{n},{desc},{t:g},{T:.5e},{100*(T-TEX)/TEX:.3f}')
    open(f'{PAGE}/data/runs_{fl}.csv', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
