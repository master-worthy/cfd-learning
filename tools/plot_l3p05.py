#!/usr/bin/env python3
"""L3-P05: square enclosure with black walls, fvDOM runs against the exact view-factor solution (tools/l3p05_exact.py).
Reads cases/L3-P05/runs/<tag>/n<n>_phi<p>/qr.gz (wall field qr, positive = absorbed by the wall).
Usage (repository root): python tools/plot_l3p05.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
import l3p05_exact as ex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L3/P05-radiation-enclosure')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L3-P05/runs', TAG)


def patch(s, name, n):
    i = s.index('boundaryField'); k = s.index('\n    ' + name + '\n', i); blk = s[k:s.index('}', k)]
    m = re.search(r'uniform\s+([-\d.eE+]+);', blk)
    if m and 'nonuniform' not in blk: return np.full(n, float(m.group(1)))
    j = s.index('(', k); e = s.index(')', j)
    return np.array([float(x) for x in s[j + 1:e].split()])


def load(n, p):
    s = gzip.open(os.path.join(RUN, f'n{n}_phi{p}', 'qr.gz'), 'rt').read()
    x = (np.arange(n) + 0.5) / n
    q = {w: patch(s, w, n) for w in ('hot', 'top', 'left', 'right')}
    top, side = q['top'], 0.5 * (q['left'] + q['right'])
    exact_top = ex.DQ * np.array([ex.f_top(v) for v in x])
    mid = 0.5 * (top[n // 2 - 1] + top[n // 2])                # x = 0.5 lies between the two central faces
    return dict(x=x, top=top, side=side, Q_hot=q['hot'].mean(), Q_top=top.mean(), Q_side=side.mean(), q_mid=mid,
                err_max=np.max(np.abs(top - exact_top)) / ex.DQ)


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    v = ex.values()
    runs = sorted((d for d in os.listdir(RUN)), key=lambda d: (int(d.split('_')[0][1:]), int(d.split('phi')[1])))
    R = {d: load(int(d.split('_')[0][1:]), int(d.split('phi')[1])) for d in runs}
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# fvDOM (OpenFOAM ESI v2412), black walls, transparent medium; rays in the plane = 4 nPhi; heat per metre of depth (W/m) = mean flux x 1 m; errors relative to the exact value; max profile error relative to sigma (Th^4 - Tc^4)\n')
        w = csv.writer(fh); w.writerow(('run', 'cells_per_side', 'nPhi', 'rays', 'Q_hot', 'Q_top', 'Q_top_err_pct', 'Q_side', 'Q_side_err_pct', 'q_top_mid', 'q_top_mid_err_pct', 'top_profile_max_err_pct'))
        w.writerow(('exact', '', '', '', f"{v['Q_hot_Wm']:.1f}", f"{v['Q_top_Wm']:.1f}", '0', f"{v['Q_side_Wm']:.1f}", '0', f"{v['q_top_mid_Wm2']:.1f}", '0', '0'))
        for d, r in R.items():
            n, p = int(d.split('_')[0][1:]), int(d.split('phi')[1])
            w.writerow((d, n, p, 4 * p, f"{-r['Q_hot']:.1f}" if False else f"{r['Q_hot']:.1f}", f"{r['Q_top']:.1f}", f"{100 * (r['Q_top'] / v['Q_top_Wm'] - 1):.2f}",
                        f"{r['Q_side']:.1f}", f"{100 * (r['Q_side'] / v['Q_side_Wm'] - 1):.2f}", f"{r['q_mid']:.1f}", f"{100 * (r['q_mid'] / v['q_top_mid_Wm2'] - 1):.2f}",
                        f"{100 * r['err_max']:.2f}"))
    for d, r in R.items(): print(d, round(r['Q_top'], 1), round(r['Q_side'], 1), round(r['q_mid'], 1), round(100 * r['err_max'], 2))
    xs = np.linspace(0, 1, 401); et = ex.DQ * np.array([ex.f_top(t) for t in xs])
    cols = {1: '#c6dbef', 2: '#9ec3e6', 4: '#6baed6', 8: '#4f8fcf', 16: '#2166ac', 32: '#0f2f57'}
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(xs, et / 1000, color=ORANGE, lw=2.6, label='exact (view factors)')
    for p in (1, 2, 4, 8, 16, 32):
        d = f'n40_phi{p}'
        if d in R: ax.step(R[d]['x'], R[d]['top'] / 1000, where='mid', color=cols[p], lw=1.3, label=f'{4 * p} rays')
    ax.set_xlabel('x on the top wall (m)'); ax.set_ylabel('absorbed flux (kW/m²)'); ax.set_xlim(0, 1); ax.legend(frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(1.01, 1))
    fig.savefig(os.path.join(FIG, 'l3p05-rays.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(xs, et / 1000, color=ORANGE, lw=2.6, label='exact')
    mc = {20: '#9ec3e6', 40: '#4f8fcf', 80: '#2166ac', 160: '#0f2f57'}
    for n in (20, 40, 80, 160):
        d = f'n{n}_phi8'
        if d in R: ax.step(R[d]['x'], R[d]['top'] / 1000, where='mid', color=mc[n], lw=1.3, label=f'{n} × {n} cells, 32 rays')
    ax.set_xlabel('x on the top wall (m)'); ax.set_ylabel('absorbed flux (kW/m²)'); ax.set_xlim(0, 1); ax.legend(frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(1.01, 1))
    fig.savefig(os.path.join(FIG, 'l3p05-mesh.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
