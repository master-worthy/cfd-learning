#!/usr/bin/env python3
"""L4-P03: Mach 2 flow over a 10-degree ramp, rhoCentralFoam runs against the exact oblique-shock solution.

From each run (mesh factors 1, 2, 4):
  shock angle: on horizontal lines y = 0.3 ... 1.0 find where p crosses the mean of p1 and the exact p2; beta = atan(y/x)
               (the shock starts at the ramp corner x = y = 0), averaged over the lines
  p2/p1: mean pressure of the wall cells on the ramp for 0.3 <= x <= 1.4 (away from the corner smearing)
  M2, rho2/rho1: mean over cells between the ramp and the shock (0.6 <= x <= 1.4, at least 0.1 from both)
Usage (repository root): python tools/plot_l4p03.py [esi-v2412]
"""
import csv, gzip, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from oblique_shock import oblique, M1, THETA
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L4/P03-supersonic-wedge')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L4-P03/runs', TAG)
EX = oblique(M1, THETA); TH = math.radians(THETA); BE = math.radians(EX['beta_deg'])
FACT = (1, 2, 4)


def internal(path, vec):
    s = gzip.open(path, 'rt').read(); i = s.index('internalField'); m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(s, i)
    j = m.end(); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(s[e], 0); e += 1
    body = s[j:e - 1]
    if vec:
        return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', body)])
    return np.array([float(x) for x in body.split()])


def load(f):
    d = os.path.join(RUN, f'n{f}')
    p = internal(f'{d}/p.gz', False); T = internal(f'{d}/T.gz', False); U = internal(f'{d}/U.gz', True); C = internal(f'{d}/C.gz', True)
    return dict(f=f, x=C[:, 0], y=C[:, 1], p=p, T=T, rho=p / T, M=np.hypot(U[:, 0], U[:, 1]) / np.sqrt(1.4 * T), ny=60 * f)


def measure(r):
    x, y, p = r['x'], r['y'], r['p']
    level = 0.5 * (1 + EX['p2_p1']); betas = []
    for yl in np.linspace(0.3, 1.0, 15):
        dy = 1.5 / r['ny']; row = np.abs(y - yl) < 0.5 * dy * 1.0001
        # cells of one row: y varies slightly over the ramp block, take the closest row by sorting on x
        xs, ps, ys = x[row], p[row], y[row]; o = np.argsort(xs); xs, ps, ys = xs[o], ps[o], ys[o]
        k = np.where((ps[:-1] < level) & (ps[1:] >= level))[0]
        if len(k):
            i = k[0]; xc = xs[i] + (level - ps[i]) * (xs[i + 1] - xs[i]) / (ps[i + 1] - ps[i]); yc = 0.5 * (ys[i] + ys[i + 1])
            betas.append(math.degrees(math.atan2(yc, xc)))
    wall = (x >= 0.3) & (x <= 1.4) & (y - x * math.tan(TH) < 1.5 / r['ny'])
    region = (x >= 0.6) & (x <= 1.4) & (y > x * math.tan(TH) + 0.1) & (y < x * math.tan(BE) - 0.1)
    return dict(beta_deg=np.mean(betas), p2_p1=p[wall].mean(), rho2_rho1=r['rho'][region].mean(), M2=r['M'][region].mean())


def main():
    R = {f: load(f) for f in FACT if os.path.isdir(os.path.join(RUN, f'n{f}'))}
    rows = [dict(run='exact', cells='', **{k: f'{EX[k]:.5f}' for k in ('beta_deg', 'p2_p1', 'rho2_rho1', 'M2')})]
    M = {}
    for f, r in R.items():
        m = measure(r); M[f] = m
        rows.append(dict(run=f'mesh {f}', cells=f'{80 * f}x{60 * f}', **{k: f'{v:.5f}' for k, v in m.items()}))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# rhoCentralFoam (OpenFOAM ESI v2412), t = 6 (steady); beta from p level crossings on y = 0.3-1.0; p2/p1 from ramp wall cells 0.3 <= x <= 1.4; rho2/rho1 and M2 averaged between ramp and shock\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows: print(r_)
    if len(R) == 3:
        g = []
        for k in ('beta_deg', 'p2_p1', 'M2'):
            res = gci(M[4][k], M[2][k], M[1][k])
            g.append(dict(quantity=k, exact=f'{EX[k]:.5f}', mesh1=f'{M[1][k]:.5f}', mesh2=f'{M[2][k]:.5f}', mesh4=f'{M[4][k]:.5f}',
                          observed_order=f"{res['p']:.2f}", extrapolated=f"{res['fext']:.5f}", GCI_fine_percent=f"{100 * res['gci']:.3f}"))
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write('# Meshes 80x60 / 160x120 / 320x240, GCI after Celik et al. 2008\n')
            w = csv.DictWriter(fh, fieldnames=list(g[0])); w.writeheader(); w.writerows(g)
        for r_ in g: print(r_)
    fine = R[max(R)]
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    tc = ax.tricontourf(fine['x'], fine['y'], fine['p'], levels=np.linspace(0.95, 1.8, 18), cmap='Blues')
    ax.plot([0, 1.5 / math.tan(BE)], [0, 1.5], color=ORANGE, lw=1.4, ls='--', label=f'exact shock, β = {EX["beta_deg"]:.2f}°')
    ax.fill([-0.5, 0, 1.5, 1.5, -0.5], [0, 0, 1.5 * math.tan(TH), -0.05, -0.05], color='#d9d9d9', ec=INK, lw=1)
    ax.set_aspect('equal'); ax.grid(False); ax.set_xlim(-0.5, 1.5); ax.set_ylim(-0.05, 1.5); ax.set_xlabel('x'); ax.set_ylabel('y')
    cb = fig.colorbar(tc, ax=ax, fraction=0.03); cb.set_label('p / p₁')
    ax.legend(frameon=False, fontsize=9, loc='upper left')
    fig.savefig(os.path.join(FIG, 'l4p03-pressure.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    # pressure along a horizontal line y = 0.6 on the three meshes
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    cols = {1: '#9ec3e6', 2: '#4f8fcf', 4: '#0f2f57'}
    for f, r in R.items():
        from scipy.interpolate import griddata          # linear interpolation of the cell values onto the line y = 0.6
        xl = np.linspace(0.4, 1.0, 600); pl = griddata((r['x'], r['y']), r['p'], (xl, np.full_like(xl, 0.6)), method='linear')
        ax.plot(xl, pl, color=cols[f], lw=1.8, label=f'{80 * f}×{60 * f}')
    xs = 0.6 / math.tan(BE); ax.plot([-0.5, xs, xs, 1.5], [1, 1, EX['p2_p1'], EX['p2_p1']], color=INK, lw=1, label='exact')
    ax.set_xlabel('x on y = 0.6'); ax.set_ylabel('p / p₁'); ax.set_xlim(0.4, 1.0); ax.legend(frameon=False, fontsize=9)
    fig.savefig(os.path.join(FIG, 'l4p03-line.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
