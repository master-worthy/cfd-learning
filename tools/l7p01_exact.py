#!/usr/bin/env python3
"""L7-P01: compare the piston-channel runs with the exact plug-flow solution and write the page data and figures.
Exact: u = a w cos(w t) everywhere; p(x, t) = -rho a w^2 sin(w t) (L - x); piston face x_p = a sin(w t).
Writes src/content/problems/L7/P01-piston-channel/data/run_<flavour>.csv and fig/l7p01-history.svg, fig/l7p01-error.svg.
Usage (repository root): python3 tools/l7p01_exact.py
"""
import os, re
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, W, L = 0.25, 2 * np.pi, 2.0
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P01-piston-channel')
RUNS = ['uniN1', 'uniN2', 'uniN4', 'invN2', 'eulerN2']
DESC = {'uniN1': 'uniform diffusivity · 40x10 · dt 0.01', 'uniN2': 'uniform · 80x20 · dt 0.005', 'uniN4': 'uniform · 160x40 · dt 0.0025',
        'invN2': 'inverseDistance · 80x20 · dt 0.005', 'eulerN2': 'uniform · 80x20 · dt 0.005 · Euler in time'}
num = lambda s: [float(x) for x in re.findall(r'[-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?', s)]
def u_ex(t): return A * W * np.cos(W * t)
def p_ex(t, x=None):
    xp = A * np.sin(W * t) if x is None else x
    return -A * W ** 2 * np.sin(W * t) * (L - xp)
def load(fl, n):
    b = os.path.join(ROOT, 'cases/L7-P01/runs', fl, n)
    U = np.array([num(l)[:2] for l in open(b + '/probe_U.dat') if not l.startswith('#')])
    P = np.array([num(l)[:2] for l in open(b + '/piston_p.dat') if not l.startswith('#')])
    Q = np.array([num(l)[:3] for l in open(b + '/probe_p.dat') if not l.startswith('#')])
    return U, P, Q
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
res = {}
for fl in ('esi-v2412', 'foundation-v13'):
    rows = ['run,setup,max_err_u_probe_pct,max_err_p_piston_pct,max_err_p_probe_pct']
    for n in RUNS:
        U, P, Q = load(fl, n); m = U[:, 0] >= 1; mp = P[:, 0] >= 1; mq = Q[:, 0] >= 1
        eu = 100 * np.max(np.abs(U[m, 1] - u_ex(U[m, 0]))) / (A * W)
        ep = 100 * np.max(np.abs(P[mp, 1] - p_ex(P[mp, 0]))) / (A * W ** 2 * L)
        eq = 100 * np.max(np.abs(Q[mq, 1] - p_ex(Q[mq, 0], 1.5))) / (A * W ** 2 * L)
        rows.append(f'{n},{DESC[n]},{eu:.4f},{ep:.4f},{eq:.4f}'); res[(fl, n)] = (eu, ep, eq)
    open(f'{PAGE}/data/run_{fl}.csv', 'w').write('\n'.join(rows) + '\n')
    print('\n'.join(rows))
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
U, P, Q = load('esi-v2412', 'uniN2'); tt = np.linspace(0, 2, 801)
fig, ax = plt.subplots(2, 1, figsize=(6.4, 5.2), sharex=True)
ax[0].plot(tt, u_ex(tt), 'k-', lw=1, label='exact'); ax[0].plot(U[::8, 0], U[::8, 1], 'o', ms=3, mfc='none', color='#1f4e8c', label='ESI, 80x20')
ax[0].set_ylabel('u at (1.5, 0.25) m  [m/s]'); ax[0].legend(frameon=False, loc='upper right')
ax[1].plot(tt, p_ex(tt), 'k-', lw=1, label='exact'); ax[1].plot(P[::8, 0], P[::8, 1], 's', ms=3, mfc='none', color='#c0392b', label='ESI, 80x20')
ax[1].set_ylabel('piston pressure p/ρ  [m²/s²]'); ax[1].set_xlabel('t  [s]'); ax[1].legend(frameon=False, loc='upper right')
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p01-history.svg'); plt.close(fig)
fig, ax = plt.subplots(figsize=(5.6, 3.8)); h = np.array([1, .5, .25])
for k, lab, mk in ((0, 'probe velocity', 'o'), (1, 'piston pressure', 's')):
    e = [res[('esi-v2412', n)][k] for n in ('uniN1', 'uniN2', 'uniN4')]
    ax.loglog(h, e, mk + '-', label=lab)
ax.loglog(h, 0.3 * h ** 2, 'k--', lw=.8, label='slope 2'); ax.loglog(h, 0.8 * h, 'k:', lw=.8, label='slope 1')
ax.set_xlabel('cell size and time step, relative to 40x10 / 0.01 s'); ax.set_ylabel('max error in 2nd period  [%]')
ax.legend(frameon=False); ax.grid(alpha=.3, which='both'); fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p01-error.svg')
