#!/usr/bin/env python3
"""L13-P01: exact linear sloshing frequency of the first mode in a 2D rectangular tank, compared with the runs.
omega^2 = g k tanh(k h), k = pi / L (Lamb, Hydrodynamics, art. 257; Faltinsen & Timokha, Sloshing, 2009, ch. 4).
Writes data/exact_values.csv, data/run_<flavour>.csv and fig/l13p01-history.svg. Usage (repository root): python3 tools/l13p01_exact.py"""
import os, csv, math
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L13/P01-sloshing-tank')
G, L, H, A, RHO, SIG = 9.81, 1.0, 0.5, 0.02, 998.2, 0.07
k = math.pi / L; w = math.sqrt(G * k * math.tanh(k * H)); T = 2 * math.pi / w
w_cap = math.sqrt((G * k + SIG * k ** 3 / RHO) * math.tanh(k * H))
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
ex = [('k', 'Wavenumber k = pi/L (1/m)', k, '.6f'), ('kh', 'Depth parameter kh', k * H, '.6f'), ('omega', 'Angular frequency omega (rad/s)', w, '.6f'),
      ('T', 'Period T (s)', T, '.6f'), ('T_shallow', 'Shallow-water estimate 2L/sqrt(gh) (s) for comparison only', 2 * L / math.sqrt(G * H), '.6f'),
      ('T_capillary_shift_pct', 'Change of T from surface tension 0.07 N/m (%)', 100 * (w / w_cap - 1), '.5f'), ('ka', 'Steepness k a', k * A, '.5f')]
with open(PAGE + '/data/exact_values.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['key', 'quantity', 'value'])
    for kk, q, v, fm in ex: wr.writerow([kk, q, format(v, fm)])
for kk, q, v, fm in ex: print(f'{kk:22s} {format(v, fm):>12s}  {q}')
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(figsize=(6.6, 3.6)); tt = np.linspace(0, 6, 1201)
ax.plot(tt, A * np.cos(w * tt) * 1000, 'k-', lw=1, label='linear theory, no damping')
for fl in ('esi-v2412', 'foundation-v13'):
    p = f'{ROOT}/cases/L13-P01/runs/{fl}/summary.csv'
    if not os.path.exists(p): continue
    out = ['mesh,cells,period_s,period_error_pct,log_decrement']
    for r in csv.DictReader(open(p)):
        N = int(r['N']); Tn = float(r['period_s'])
        out.append(f'{40 * N}x{32 * N},{r["cells"]},{Tn:.4f},{100 * (Tn - T) / T:.3f},{float(r["log_decrement"]):.4f}')
        if fl == 'esi-v2412':
            d = np.genfromtxt(f'{ROOT}/cases/L13-P01/runs/{fl}/N{N}/eta_wall.csv', delimiter=',', names=True)
            ax.plot(d['t'], d['eta_wall'] * 1000, lw=1.1, alpha=.85, label=f'ESI, {40 * N}x{32 * N}')
    open(f'{PAGE}/data/run_{fl}.csv', 'w').write('\n'.join(out) + '\n'); print(fl); print('\n'.join(out))
ax.set_xlabel('t  [s]'); ax.set_ylabel('surface elevation at the left wall  [mm]')
ax.legend(frameon=False, fontsize=8, ncol=2, loc='lower left'); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(PAGE + '/fig/l13p01-history.svg'); plt.close(fig)
