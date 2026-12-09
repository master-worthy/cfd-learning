#!/usr/bin/env python3
"""L3-P01: local and fully developed Nusselt numbers from the laminar heated-pipe runs, against the derived values.

Units: D = 1 (R = 0.5), Ub = 1, alpha = 0.01 (Pe_D = 100), pipe 40 D. For each axial column of cells:
  bulk temperature T_b = sum(u T r) / sum(u r)  (r = cell-centre radius; wedge cell volume is proportional to r)
  cwt: wall gradient (T_w - T_P)/(dr/2) with T_w = 1;  chf: gradient 1, T_w = T_P + dr/2
  Nu_D = D * gradient / (T_w - T_b)
Fully developed value: mean over 30 <= x/D <= 36. Usage (repository root): python tools/plot_l3p01.py [esi-v2412]
"""
import csv, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L3/P01-heated-pipe')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L3-P01/runs', TAG)
R, D, PE = 0.5, 1.0, 100.0
NYS = (10, 20, 40)
MESH = {10: '#9ec3e6', 20: '#4f8fcf', 40: '#0f2f57'}
REF = {'cwt': 3.657241, 'chf': 48 / 11}       # data/reference_nu_laminar.csv (cwt at Pe_D = 100)
NAME = {'cwt': 'constant wall temperature', 'chf': 'constant wall heat flux'}


def internal(path, vec):
    s = open(path).read(); i = s.index('internalField'); m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(s, i)
    j = m.end(); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(s[e], 0); e += 1
    body = s[j:e - 1]
    if vec:
        return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', body)])
    return np.array([float(x) for x in body.split()])


def local_nu(case, ny):
    d = os.path.join(RUN, f'{case}_ny{ny}')
    T = internal(f'{d}/T', False); U = internal(f'{d}/U', True)[:, 0]; C = internal(f'{d}/C', True)
    nx = len(T) // ny; o = np.lexsort((C[:, 0], C[:, 1]))
    T, U, x, r = (a[o].reshape(ny, nx) for a in (T, U, C[:, 0], C[:, 1]))
    dr = R / ny
    Tb = (U * T * r).sum(0) / (U * r).sum(0)
    if case == 'cwt':
        Tw = np.ones(nx); g = (Tw - T[-1]) / (dr / 2)
    else:
        g = np.ones(nx); Tw = T[-1] + dr / 2
    nu = D * g / (Tw - Tb)
    xs = x[0]; fd = (xs >= 30) & (xs <= 36)
    return xs, nu, nu[fd].mean(), nu[fd].std()


def main():
    res = {(c, n): local_nu(c, n) for c in ('cwt', 'chf') for n in NYS}
    rows, g = [], []
    for c in ('cwt', 'chf'):
        for n in NYS:
            _, _, m, s = res[(c, n)]
            rows.append(dict(case=c, mesh=f'{40 * n}x{n}', nu_fully_developed=f'{m:.5f}', spread_30_36D=f'{s:.1e}', reference=f'{REF[c]:.5f}', error_pct=f'{100 * (m / REF[c] - 1):.3f}'))
        f = [res[(c, n)][2] for n in NYS]; r = gci(f[2], f[1], f[0])
        g.append(dict(case=NAME[c], reference=f'{REF[c]:.5f}', ny10=f'{f[0]:.5f}', ny20=f'{f[1]:.5f}', ny40=f'{f[2]:.5f}',
                      observed_order=f"{r['p']:.2f}", extrapolated=f"{r['fext']:.5f}", GCI_fine_percent=f"{100 * r['gci']:.3f}"))
    for row in rows:                       # thermal entry length: first x where local Nu is within 5 % and 1 % of the reference
        xs, nu, _, _ = res[(row['case'], int(row['mesh'].split('x')[1]))]
        for tol in (5, 1):
            ok = np.abs(nu / REF[row['case']] - 1) <= tol / 100
            bad = np.where(~ok & (xs < 30))[0]
            row[f'x_within_{tol}pct_D'] = f'{xs[bad[-1] + 1]:.2f}' if len(bad) else ''
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(os.path.join(DATA, f'gci_nu_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# Fully developed Nu_D (mean over 30-36 D), Pe_D = 100, meshes 400x10 / 800x20 / 1600x40, GCI after Celik et al. 2008\n')
        w = csv.DictWriter(fh, fieldnames=list(g[0])); w.writeheader(); w.writerows(g)
    for r_ in rows: print(r_)
    for r_ in g: print(r_)
    # local Nu along the pipe, finest mesh, both cases, against x+ = x/(D Pe)
    fig, ax = plt.subplots(figsize=(6.6, 3.9))
    for c, col in (('chf', ORANGE), ('cwt', BLUE)):
        xs, nu, m, _ = res[(c, 40)]
        ax.plot(xs / (D * PE), nu, color=col, lw=2, label=f'{NAME[c]} (1600×40)')
        ax.axhline(REF[c], color=col, lw=1, ls='--')
        ax.text(0.39, REF[c] + (0.25 if c == 'chf' else -0.9), f'fully developed {REF[c]:.4f}', color=INK, ha='right', fontsize=8)
    ax.set_xscale('log'); ax.set_xlim(1e-3, 0.4); ax.set_ylim(0, 20)
    ax.set_xlabel('x / (D Pe)'); ax.set_ylabel('local Nu$_D$'); ax.legend(frameon=False, fontsize=9)
    fig.savefig(os.path.join(FIG, 'l3p01-local-nu.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote fig/l3p01-local-nu.svg')


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True); main()
