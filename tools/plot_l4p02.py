#!/usr/bin/env python3
"""L4-P02: Sod shock tube, rhoCentralFoam runs against the exact Riemann solution (tools/sod_exact.py).

Measured from each run at t = 0.2: p and u in the middle of the star region (x = 0.586), the shock position (where rho crosses
the mean of rho*_R and rho_R), the contact position (where rho crosses the mean of rho*_L and rho*_R), and the L1 error of rho.
Usage (repository root): python tools/plot_l4p02.py [esi-v2412]
"""
import csv, glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from sod_exact import waves, sample, SOD_L, SOD_R, X0, T_END, G

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L4/P02-sod-shock-tube')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L4-P02/runs', TAG)
W = waves(SOD_L, SOD_R)
NS = (100, 200, 400, 800)
MESH = {100: '#c6dbef', 200: '#9ec3e6', 400: '#4f8fcf', 800: '#0f2f57'}


def load(name):
    a = np.loadtxt(glob.glob(f'{RUN}/{name}/*.xy')[0])   # x, T, p, rho, Ux, Uy, Uz
    return dict(x=a[:, 0], T=a[:, 1], p=a[:, 2], rho=a[:, 3], u=a[:, 4])


def exact(x):
    return np.array([sample(SOD_L, SOD_R, (xi - X0) / T_END) for xi in x])


def crossing(x, f, level, lo, hi):
    m = (x > lo) & (x < hi); xs, fs = x[m], f[m]
    i = np.where(np.diff(np.sign(fs - level)) != 0)[0][-1]
    return xs[i] + (level - fs[i]) * (xs[i + 1] - xs[i]) / (fs[i + 1] - fs[i])


def measure(r):
    xm = 0.5 * (X0 + W['tail_L'] * T_END + X0 + W['u_star'] * T_END)
    ex = exact(r['x']); dx = r['x'][1] - r['x'][0]
    return dict(p_star=np.interp(xm, r['x'], r['p']), u_star=np.interp(xm, r['x'], r['u']),
                x_shock=crossing(r['x'], r['rho'], 0.5 * (W['rho_star_R'] + SOD_R[0]), 0.75, 0.95),
                x_contact=crossing(r['x'], r['rho'], 0.5 * (W['rho_star_L'] + W['rho_star_R']), 0.6, 0.78),
                L1_rho=np.sum(np.abs(r['rho'] - ex[:, 0])) * dx)


def main():
    R = {f'nx{n}': load(f'nx{n}') for n in NS}; R['nx400_firstorder'] = load('nx400_firstorder'); R['nx800_co0.2'] = load('nx800_co0.2')
    ref = dict(p_star=W['p_star'], u_star=W['u_star'], x_shock=X0 + W['shock_R'] * T_END, x_contact=X0 + W['u_star'] * T_END, L1_rho=0.0)
    rows = [dict(run='exact', cells='', scheme='', **{k: f'{v:.5f}' for k, v in ref.items()})]
    M = {}
    for name, r in R.items():
        m = measure(r); M[name] = m
        rows.append(dict(run=name, cells=len(r['x']), scheme='first order (upwind)' if 'first' in name else ('Kurganov + vanLeer; maxCo 0.2' if 'co0.2' in name else 'Kurganov + vanLeer; maxCo 0.1'),
                         **{k: f'{v:.5f}' for k, v in m.items()}))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# rhoCentralFoam (OpenFOAM ESI v2412) at t = 0.2; p*, u* at x = 0.586; positions from density level crossings; L1 = sum |rho - rho_exact| dx\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows: print(r_)
    L1 = [M[f'nx{n}']['L1_rho'] for n in NS]
    print('observed L1 orders', [round(np.log2(L1[i] / L1[i + 1]), 3) for i in range(3)])
    # profiles
    xe = np.linspace(0, 1, 2001); ex = exact(xe)
    fig, axs = plt.subplots(2, 2, figsize=(9.6, 6.2), sharex=True)
    for ax, (k, j, lab) in zip(axs.flat, [('rho', 0, 'density ρ'), ('u', 1, 'velocity u'), ('p', 2, 'pressure p'), ('e', None, 'internal energy e = p/((γ−1)ρ)')]):
        ye = ex[:, j] if j is not None else ex[:, 2] / ((G - 1) * ex[:, 0])
        ax.plot(xe, ye, color=INK, lw=1.2, label='exact')
        for name, col, ls in (('nx100', MESH[200], '-'), ('nx400', BLUE, '-'), ('nx400_firstorder', ORANGE, '--')):
            r = R[name]; y = r[k] if k != 'e' else r['p'] / ((G - 1) * r['rho'])
            ax.plot(r['x'], y, color=col, lw=1.6, ls=ls, label={'nx100': '100 cells', 'nx400': '400 cells', 'nx400_firstorder': '400 cells, first order'}[name])
        ax.set_ylabel(lab)
    for ax in axs[1]: ax.set_xlabel('x (t = 0.2)')
    axs[0, 0].legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, 'l4p02-profiles.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    ax.loglog([1 / n for n in NS], L1, marker='o', color=BLUE, lw=2, ms=8, label='Kurganov + vanLeer')
    ax.loglog([1 / 400], [M['nx400_firstorder']['L1_rho']], marker='s', color=ORANGE, ls='none', ms=8, label='first order, 400 cells')
    h = np.array([1 / 100, 1 / 800]); ax.loglog(h, L1[0] * (h / h[0]) ** 1, color=INK, lw=0.8, ls=':', label='slope 1')
    ax.loglog([1 / 800], [M['nx800_co0.2']['L1_rho']], marker='^', color=NAVY, ls='none', ms=8, label='maxCo 0.2, 800 cells')
    ax.set_xlabel('cell size Δx'); ax.set_ylabel('L1 error of ρ'); ax.legend(frameon=False, fontsize=9); ax.minorticks_off()
    ax.set_xticks([1 / 800, 1 / 400, 1 / 200, 1 / 100]); ax.set_xticklabels(['1/800', '1/400', '1/200', '1/100'])
    fig.savefig(os.path.join(FIG, 'l4p02-l1error.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    m = (xe > 0.66) & (xe < 0.9); ax.plot(xe[m], ex[m, 1], color=INK, lw=1.2, label='exact')
    for name, col, lab in (('nx800', BLUE, '800 cells, maxCo 0.1'), ('nx800_co0.2', ORANGE, '800 cells, maxCo 0.2')):
        r = R[name]; k = (r['x'] > 0.66) & (r['x'] < 0.9); ax.plot(r['x'][k], r['u'][k], color=col, lw=1.4, label=lab)
    ax.set_xlabel('x (t = 0.2)'); ax.set_ylabel('velocity u'); ax.set_ylim(0.8, 1.0); ax.legend(frameon=False, fontsize=9)
    fig.savefig(os.path.join(FIG, 'l4p02-courant.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
