#!/usr/bin/env python3
"""L7-P08: exact period of the cylinder on a spring (potential-flow added mass in a concentric annulus) and comparison with
the runs. m_a = rho pi R^2 (Rb^2 + R^2)/(Rb^2 - R^2); T = 2 pi sqrt((m + m_a)/k) = 1 s by the choice of k.
Period = twice the mean spacing of the crossings of equilibrium; amplitude decay = last half-cycle peak / first.
Usage (repository root): python3 tools/l7p08_exact.py
"""
import math, os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P08-six-dof-spring')
R, RB, A0 = 0.05, 0.2, 0.0025
CA = (RB ** 2 + R ** 2) / (RB ** 2 - R ** 2); T_EX = 1.0; T_VAC = T_EX / math.sqrt(1 + CA)
RUNS = [('base', '3 840 cells · dt 0.005 s · relaxation 0.4 · 10 outer correctors'), ('N2', '15 360 cells · dt 0.0025 s · relaxation 0.4 · 10 outer · to t = 2 s'),
        ('relax1', 'as base · no acceleration relaxation (1.0)'), ('weak', 'as base · 1 outer corrector (body moved once per step)'), ('weakNoRelax', '1 outer corrector · no acceleration relaxation')]
def load(fl, n):
    p = os.path.join(ROOT, 'cases/L7-P08/runs', fl, n, 'centre_of_mass.dat')
    if not os.path.exists(p): return None
    a = []
    for l in open(p):
        try:
            t = float(l.split()[0]); y = float(l.split('(')[1].split()[1]); a.append((t, y + A0))
        except (IndexError, ValueError): pass
    return np.array(a) if a else None
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
open(PAGE + '/data/exact.csv', 'w').write(f'quantity,value\nadded mass coefficient C_a,{CA:.6f}\nperiod with fluid (s),{T_EX:.6f}\nperiod without fluid (s),{T_VAC:.6f}\n')
for fl in ('esi-v2412', 'foundation-v13'):
    rows = ['run,set-up,end time (s),period (s),error %,amplitude after last half cycle %']
    for n, desc in RUNS:
        a = load(fl, n)
        if a is None: continue
        t, y = a[:, 0], a[:, 1]
        z = [t[i] - y[i] * (t[i + 1] - t[i]) / (y[i + 1] - y[i]) for i in range(len(y) - 1) if y[i] * y[i + 1] < 0]
        bad = (not np.all(np.isfinite(y))) or np.max(np.abs(y)) > 10 * A0 or t[-1] < 1.99
        if len(z) < 2 or bad:
            rows.append(f'{n},{desc},{t[-1]:.3f},unstable,–,–'); continue
        T = 2 * (z[-1] - z[0]) / (len(z) - 1)
        amp = 100 * np.max(np.abs(y[t > z[-2]])) / A0
        rows.append(f'{n},{desc},{t[-1]:.3f},{T:.5f},{100*(T-T_EX)/T_EX:.3f},{amp:.1f}')
    open(f'{PAGE}/data/runs_{fl}.csv', 'w').write('\n'.join(rows) + '\n'); print('\n'.join(rows))
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(figsize=(6.4, 3.8)); tt = np.linspace(0, 3, 601)
ax.plot(tt, A0 * np.cos(2 * np.pi * tt / T_EX) * 1e3, 'k-', lw=1, label='exact, with added mass (T = 1 s)')
ax.plot(tt, A0 * np.cos(2 * np.pi * tt / T_VAC) * 1e3, 'k:', lw=1, label=f'without fluid (T = {T_VAC:.3f} s)')
a = load('esi-v2412', 'base')
if a is not None: ax.plot(a[::8, 0], a[::8, 1] * 1e3, 'o', ms=3, mfc='none', color='#1f4e8c', label='ESI, 3 840 cells')
ax.set_xlabel('t  [s]'); ax.set_ylabel('y − y_eq  [mm]'); ax.legend(frameon=False, fontsize=8, loc='lower left'); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p08-motion.svg')
