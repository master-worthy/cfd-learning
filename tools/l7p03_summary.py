#!/usr/bin/env python3
"""L7-P03: Fourier-averaged added-mass and drag coefficients of the oscillating cylinder (Re = 100, KC = 5, beta = 20).
Cylinder velocity u = -U0 cos(w t), acceleration a = U0 w sin(w t), w = 2 pi f, A = U0 / w.
C_m = -<F a> / (0.5 rho (pi D^2/4) A^2 w^4),  C_d = -<F u> / ((2/(3 pi)) rho D U0^3), F per metre, averaged over periods 3-6.
Reference band (arXiv 2103.06210, Table 3, opened 2026-12-11): C_m 1.40-1.47, C_d 2.02-2.10.
Usage (repository root): python3 tools/l7p03_summary.py
"""
import math, os, re
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P03-remeshing-oscillating')
D, DZ, U0, F, RHO = 0.1, 0.01, 1.0, 2.0, 1.0
W = 2 * math.pi * F; A = U0 / W; T0, T1 = 1.0, 3.0
RUNS = [('base', '20 480 cells · dt 0.0005 s · quadratic inverseDistance'), ('uniform', 'as base · uniform diffusivity'),
        ('N2', '81 920 cells · dt 0.00025 s'), ('dt2', 'as base · dt 0.001 s')]
num = lambda s: [float(x) for x in re.findall(r'[-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?', s)]
def coeffs(p):
    L = open(p).read().split('\n'); split = any('forces(pressure viscous)' in l for l in L[:5])   # Foundation: (pressure) (viscous)
    V = [v for v in (num(l) for l in L if l.strip() and not l.startswith('#')) if len(v) >= 4]
    d = np.array([[v[0], v[1] + v[4], v[2] + v[5], v[3] + v[6]] if split else v[:4] for v in V])
    t, fx = d[:, 0], d[:, 1] / DZ
    m = (t > T0 - 1e-9) & (t <= T1 + 1e-9); t, fx = t[m], fx[m]
    u, a = -U0 * np.cos(W * t), U0 * W * np.sin(W * t)
    avg = lambda y: np.trapezoid(y, t) / (t[-1] - t[0])
    cm = -avg(fx * a) / (0.5 * RHO * math.pi * D ** 2 / 4 * A ** 2 * W ** 4)
    cd = -avg(fx * u) / (2 / (3 * math.pi) * RHO * D * U0 ** 3)
    return cm, cd, t, fx, d
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
for fl in ('esi-v2412', 'foundation-v13'):
    rows = ['run,set-up,end time (s),C_m,C_d,C_m in 1.40-1.47,C_d in 2.02-2.10']
    for n, desc in RUNS:
        b = os.path.join(ROOT, 'cases/L7-P03/runs', fl, n)
        if not os.path.isdir(b): continue
        cm, cd, t, fx, d = coeffs(b + '/forces.dat'); te = d[-1, 0]
        if te < T1 - 0.01: rows.append(f'{n},{desc},{te:.3f},failed,–,–,–'); continue
        rows.append(f'{n},{desc},{te:.3f},{cm:.3f},{cd:.3f},{"yes" if 1.40 <= round(cm, 2) <= 1.47 else "no"},{"yes" if 2.02 <= round(cd, 2) <= 2.10 else "no"}')
    open(f'{PAGE}/data/runs_{fl}.csv', 'w').write('\n'.join(rows) + '\n'); print('\n'.join(rows))
b = os.path.join(ROOT, 'cases/L7-P03/runs/esi-v2412/base')
if os.path.isdir(b):
    cm, cd, t, fx, d = coeffs(b + '/forces.dat')
    tt = d[:, 0]; u, a = -U0 * np.cos(W * tt), U0 * W * np.sin(W * tt)
    mor = -cm * RHO * math.pi * D ** 2 / 4 * a - 0.5 * RHO * D * cd * u * np.abs(u)
    plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.plot(tt, d[:, 1] / DZ, lw=1, label='OpenFOAM ESI, 20 480 cells')
    ax.plot(tt, mor, 'k--', lw=.8, label=f'Morison fit, C_m = {cm:.2f}, C_d = {cd:.2f}')
    ax.axvspan(T0, T1, color='0.92', zorder=0, label='averaging window')
    ax.set_xlabel('t  [s]'); ax.set_ylabel('F_x  [N/m]'); ax.set_xlim(0, 3); ax.set_ylim(-0.25, 0.25); ax.grid(alpha=.3); ax.legend(frameon=False, fontsize=8, loc='upper right')
    fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p03-force.svg'); plt.close(fig)
