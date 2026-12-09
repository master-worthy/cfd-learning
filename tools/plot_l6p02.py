#!/usr/bin/env python3
"""L6-P02: laminar T-junction mixing, check of the species mass balance and of the outlet mixing.

Exact (conservation of mass and of species A): the mixing-cup (flux-weighted) outlet mass fraction equals
  m_branch / (m_main + m_branch) = (1 x 0.5) / (1 x 1 + 1 x 0.5) = 1/3, whatever the mesh or the mixing.
Also reported: the area-weighted outlet average (not conserved, a common reporting mistake) and the outlet non-uniformity
(coefficient of variation of the mass fraction, flux-weighted), which depends on the mixing and has no exact value.
Usage (repository root): python tools/plot_l6p02.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L6/P02-t-junction')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L6-P02/runs', TAG)
NS = (1, 2, 4)
MESH = {1: '#9ec3e6', 2: '#4f8fcf', 4: '#0f2f57'}
EXACT = 1 / 3


def lst(body, vec):
    m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(body)
    j = m.end(); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(body[e], 0); e += 1
    s = body[j:e - 1]
    if vec: return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', s)])
    return np.array([float(x) for x in s.split()])


def read(path, vec, patch=None, nfaces=None):
    s = gzip.open(path, 'rt').read()
    if patch is None:
        return lst(s[s.index('internalField'):], vec)
    i = s.index('boundaryField'); k = s.index(patch, i); blk = s[k:s.index('}', k)]
    m = re.search(r'value\s+uniform\s+([-\d.eE+]+);', blk)
    if m:                                                      # uniform face values: nfaces equal entries
        return np.full(nfaces, float(m.group(1)))
    return lst(s[k:], vec)


def load(n):
    d = os.path.join(RUN, f'N{n}')
    T = read(f'{d}/T.gz', False); C = read(f'{d}/C.gz', True)
    phi = read(f'{d}/phi.gz', False, 'outlet'); Cf = read(f'{d}/C.gz', True, 'outlet')
    phi_mi = read(f'{d}/phi.gz', False, 'inletMain', 10 * n); phi_br = read(f'{d}/phi.gz', False, 'inletBranch', 5 * n)  # 10 N and 5 N faces
    # zeroGradient outlet: face value = value of the adjacent cell (the cell nearest to each outlet face centre)
    Tf = np.array([T[np.argmin((C[:, 0] - f[0]) ** 2 + (C[:, 1] - f[1]) ** 2)] for f in Cf])
    area = np.ones_like(phi)                                   # equal face areas on the uniform outlet
    mw = np.sum(phi * Tf) / np.sum(phi); aw = np.sum(area * Tf) / np.sum(area)
    cov = np.sqrt(np.sum(phi * (Tf - mw) ** 2) / np.sum(phi)) / mw
    return dict(mw=mw, aw=aw, cov=cov, y=Cf[:, 1], Tf=Tf, mass=(np.sum(phi) + np.sum(phi_mi) + np.sum(phi_br)) / np.sum(phi), T=T, C=C,
                q_main=-np.sum(phi_mi), q_branch=-np.sum(phi_br), q_out=np.sum(phi))


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    R = {n: load(n) for n in NS}
    rows = [dict(run='exact (mass balance)', cell_size_m='', outlet_mass_weighted=f'{EXACT:.6f}', error_pct='0', outlet_area_weighted='', cov_outlet='', flow_imbalance='0')]
    for n, r in R.items():
        rows.append(dict(run=f'N{n}', cell_size_m=f'{0.1 / n:g}', outlet_mass_weighted=f"{r['mw']:.6f}", error_pct=f"{100 * (r['mw'] / EXACT - 1):.1e}",
                         outlet_area_weighted=f"{r['aw']:.6f}", cov_outlet=f"{r['cov']:.4f}", flow_imbalance=f"{r['mass']:.1e}"))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# OpenFOAM ESI v2412: simpleFoam then scalarTransportFoam; outlet averages of the mass fraction of A; CoV = flux-weighted standard deviation / mean at the outlet; flow imbalance = (sum of all boundary fluxes) / outlet flux\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows: print(r_)
    f = [R[n]['cov'] for n in NS]; res = gci(f[2], f[1], f[0])
    with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# Outlet coefficient of variation, cell sizes 0.1 / 0.05 / 0.025 m, GCI after Celik et al. 2008 (no exact value)\n')
        fh.write('quantity,N1,N2,N4,observed_order,extrapolated,GCI_fine_percent\n')
        fh.write(f"outlet CoV,{f[0]:.5f},{f[1]:.5f},{f[2]:.5f},{res['p']:.2f},{res['fext']:.5f},{100 * res['gci']:.3f}\n")
    print(res)
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    for n, r in R.items():
        o = np.argsort(r['y']); ax.plot(r['Tf'][o], r['y'][o], color=MESH[n], lw=1.8, label=f'cell size {0.1 / n:g} m')
    ax.axvline(EXACT, color=ORANGE, lw=1, ls='--', label='mixing-cup average 1/3 (exact)')
    ax.set_xlabel('mass fraction of A at the outlet (x = 6 m)'); ax.set_ylabel('y (m)'); ax.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, 'l6p02-outlet.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    r = R[4]
    fig, ax = plt.subplots(figsize=(9, 2.9))
    import matplotlib.tri as mtri
    tri = mtri.Triangulation(r['C'][:, 0], r['C'][:, 1])
    xm, ym = r['C'][tri.triangles, 0].mean(1), r['C'][tri.triangles, 1].mean(1)
    tri.set_mask((ym < 0) & ((xm < 0) | (xm > 0.5)))           # drop triangles outside the T (the two lower corners)
    Tc = np.clip(r['T'], 0, 1)                                 # bounded scheme: overshoot of order 1e-6 at most; clip for the colour scale
    print('T range', r['T'].min(), r['T'].max())
    tc = ax.tricontourf(tri, Tc, levels=np.r_[np.linspace(0, 0.95, 20), 1.001], cmap='Blues')
    ax.set_aspect('equal'); ax.grid(False); ax.set_xlim(-3, 6); ax.set_ylim(-2, 1); ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)')
    cb = fig.colorbar(tc, ax=ax, fraction=0.02, pad=0.01, ticks=[0, 0.5, 1]); cb.set_label('mass fraction of A')
    fig.savefig(os.path.join(FIG, 'l6p02-field.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
