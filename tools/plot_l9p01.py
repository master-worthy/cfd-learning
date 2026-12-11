#!/usr/bin/env python3
"""L9-P01: compare the nozzle runs with the exact quasi-1D solution (tools/l9p01_exact.py must have written the page data).
Writes data/run_<flavour>.csv and fig/l9p01-centreline.svg, fig/l9p01-mesh.svg. Usage (repository root): python3 tools/plot_l9p01.py"""
import os, csv
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L9/P01-cd-nozzle')
EX = {r['key']: float(r['value']) for r in csv.DictReader(open(PAGE + '/data/exact_values.csv'))}
for fl in ('esi-v2412', 'foundation-v13'):
    out = ['case,mesh,mass_flow_parameter,mdot_error_pct,exit_Mach,exit_Mach_error_pct,x_shock,x_shock_error_m']
    for r in csv.DictReader(open(f'{ROOT}/cases/L9-P01/runs/{fl}/summary.csv')):
        N = int(r['N']); m = float(r['mdot_full']); Me = float(r['Me'])
        Mex = EX['Me_A'] if r['case'] == 'supersonicExit' else EX['Me_B']
        xs = r['x_shock']; xe = '' if xs == 'nan' else f'{float(xs) - 0.75:+.4f}'
        out.append(f"{r['case']},{100 * N}x{10 * N},{m / 0.2:.5f},{100 * (m - EX['mdot']) / EX['mdot']:.3f},{Me:.4f},{100 * (Me - Mex) / Mex:.3f},{'' if xs == 'nan' else xs},{xe}")
    open(f'{PAGE}/data/run_{fl}.csv', 'w').write('\n'.join(out) + '\n'); print(fl); print('\n'.join(out))
ex = np.genfromtxt(PAGE + '/data/exact_profiles.csv', delimiter=',', names=True)
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(2, 1, figsize=(6.4, 5.6), sharex=True)
for case, key, col in (('supersonicExit', 'A', '#1f4e8c'), ('shockInNozzle', 'B', '#c0392b')):
    ax[0].plot(ex['x'], ex['M_' + key], 'k-', lw=1)
    ax[1].plot(ex['x'], ex['p_' + key], 'k-', lw=1)
    for N, mk in ((1, 'o'), (4, '.')):
        f = f'{ROOT}/cases/L9-P01/runs/esi-v2412/{case}_N{N}/centreline.csv'
        if not os.path.exists(f): continue
        d = np.genfromtxt(f, delimiter=',', names=True)
        s = max(1, len(d) // 50)
        lab = f"{'case A' if key == 'A' else 'case B'}, ESI {100 * N}x{10 * N}"
        ax[0].plot(d['x'][::s], d['M'][::s], mk, ms=4, mfc='none', color=col, alpha=1 if N == 4 else .6, label=lab)
        ax[1].plot(d['x'][::s], d['p'][::s], mk, ms=4, mfc='none', color=col, alpha=1 if N == 4 else .6)
ax[0].plot([], [], 'k-', lw=1, label='exact quasi-1D'); ax[0].legend(frameon=False, fontsize=8, ncol=2)
ax[0].set_ylabel('Mach number on the centreline'); ax[1].set_ylabel('p / p0 on the centreline'); ax[1].set_xlabel('x  [m]')
for a in ax: a.grid(alpha=.3); a.axvline(0.5, color='grey', lw=.6, ls=':')
fig.tight_layout(); fig.savefig(PAGE + '/fig/l9p01-centreline.svg'); plt.close(fig)
# mesh picture: the coarse half-nozzle grid
fig, ax = plt.subplots(figsize=(6.4, 1.9)); nx, ny = 100, 10
xs = np.linspace(0, 1, nx + 1); h = 0.1 * (1 + 2 * (xs - 0.5) ** 2)
for j in range(ny + 1): ax.plot(xs, h * j / ny, 'k-', lw=.35)
for i in range(0, nx + 1): ax.plot([xs[i]] * 2, [0, h[i]], 'k-', lw=.35)
ax.set_aspect('equal'); ax.set_xlabel('x  [m]'); ax.set_ylabel('y  [m]')
fig.tight_layout(); fig.savefig(PAGE + '/fig/l9p01-mesh.svg'); plt.close(fig)
