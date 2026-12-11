#!/usr/bin/env python3
"""L12-P01: exact pressure drop of the packed-bed plug (Ergun = Darcy-Forchheimer with Ergun coefficients),
compared with the runs. Writes data/exact_values.csv, data/run_<flavour>.csv and fig/l12p01-convergence.svg,
fig/l12p01-profile.svg. Usage (repository root): python3 tools/l12p01_exact.py"""
import os, csv
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L12/P01-porous-plug')
RHO, MU, DP, EPS, L = 1.225, 1.7894e-5, 0.002, 0.4, 0.2
ALPHA = DP ** 2 * EPS ** 3 / (150 * (1 - EPS) ** 2)        # permeability, m2
C2 = 3.5 * (1 - EPS) / (DP * EPS ** 3)                      # inertial resistance, 1/m
def dp(U): return L * (MU / ALPHA * U + C2 * 0.5 * RHO * U * U)
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
ex = [('alpha', 'Permeability alpha (m2)', ALPHA, '.6e'), ('inv_alpha', 'Viscous resistance 1/alpha (1/m2)', 1 / ALPHA, '.6e'),
      ('C2', 'Inertial resistance C2 (1/m)', C2, '.4f'),
      ('dp_05', 'Pressure drop at U = 0.5 m/s (Pa)', dp(0.5), '.4f'), ('dp_05_visc', '  of which viscous (Pa)', L * MU / ALPHA * 0.5, '.4f'),
      ('dp_2', 'Pressure drop at U = 2 m/s (Pa)', dp(2), '.4f'), ('dp_2_visc', '  of which viscous (Pa)', L * MU / ALPHA * 2, '.4f'),
      ('Re_p_2', 'Particle Reynolds number rho U Dp / (mu (1 - eps)) at 2 m/s', RHO * 2 * DP / (MU * (1 - EPS)), '.2f')]
with open(PAGE + '/data/exact_values.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'quantity', 'value'])
    for k, q, v, fm in ex: w.writerow([k, q, format(v, fm)])
for k, q, v, fm in ex: print(f'{k:12s} {format(v, fm):>14s}  {q}')
res = {}
for fl in ('esi-v2412', 'foundation-v13'):
    rows = list(csv.DictReader(open(f'{ROOT}/cases/L12-P01/runs/{fl}/summary.csv')))
    out = ['U_m_s,cells_in_plug,dp_Pa,error_pct']
    for r in rows:
        U, n, d = float(r['U']), int(r['cells_in_plug']), float(r['dp_Pa'])
        out.append(f'{U:g},{n},{d:.2f},{100 * (d - dp(U)) / dp(U):.3f}'); res[(fl, U, n)] = d
    for U in (0.5, 2.0):   # Richardson extrapolation from the two finest meshes, observed order from the three finest
        f1, f2, f3 = res[(fl, U, 80)], res[(fl, U, 40)], res[(fl, U, 20)]
        pobs = np.log((f3 - f2) / (f2 - f1)) / np.log(2); fe = f1 + (f1 - f2) / (2 ** pobs - 1)
        out.append(f'{U:g},extrapolated (order {pobs:.2f}),{fe:.2f},{100 * (fe - dp(U)) / dp(U):.3f}')
    open(f'{PAGE}/data/run_{fl}.csv', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(figsize=(5.6, 3.8)); n = np.array([10, 20, 40, 80])
for U, mk in ((0.5, 'o'), (2.0, 's')):
    e = [abs(res[('esi-v2412', U, k)] - dp(U)) / dp(U) * 100 for k in n]
    ax.loglog(n, e, mk + '-', mfc='none', label=f'U = {U:g} m/s (ESI)')
    ef = [abs(res[('foundation-v13', U, k)] - dp(U)) / dp(U) * 100 for k in n]
    ax.loglog(n, ef, 'k+', ms=8, label='Foundation' if U == 0.5 else None)
ax.loglog(n, 70 / n, 'k:', lw=.8, label='slope −1 (first order)')
ax.set_xlabel('cells across the 0.2 m plug'); ax.set_ylabel('|error| in pressure drop  [%]')
ax.legend(frameon=False, fontsize=9); ax.grid(alpha=.3, which='both'); fig.tight_layout(); fig.savefig(PAGE + '/fig/l12p01-convergence.svg'); plt.close(fig)
fig, ax = plt.subplots(2, 1, figsize=(6.4, 5.0), sharex=True)
xs = np.linspace(0, 1, 401); pex = np.where(xs < 0.4, dp(0.5), np.where(xs > 0.6, 0, dp(0.5) * (0.6 - xs) / 0.2))
ax[0].plot(xs, pex, 'k-', lw=1, label='exact')
for n_, mk, col in ((10, 'o', '#c0392b'), (40, '.', '#1f4e8c')):
    d = np.genfromtxt(f'{ROOT}/cases/L12-P01/runs/esi-v2412/U0.5_N{n_ // 10}/cells.csv', delimiter=',', names=True)
    ax[0].plot(d['x'], d['p_Pa'], mk, ms=4, mfc='none', color=col, label=f'ESI, {n_} cells in the plug')
    ax[1].plot(d['x'], d['Ux'], mk + '-', ms=4, lw=.6, mfc='none', color=col)
ax[1].axhline(0.5, color='k', lw=1)
for a in ax:
    a.axvspan(0.4, 0.6, color='#d9c9a3', alpha=.35, lw=0); a.grid(alpha=.3)
ax[0].set_ylabel('gauge pressure  [Pa]'); ax[0].legend(frameon=False, fontsize=9)
ax[1].set_ylabel('cell-centre u  [m/s]'); ax[1].set_xlabel('x  [m]   (shaded: porous zone)')
fig.tight_layout(); fig.savefig(PAGE + '/fig/l12p01-profile.svg'); plt.close(fig)
