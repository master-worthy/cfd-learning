#!/usr/bin/env python3
"""L6-P01: two-stream mixing by binary diffusion in plug flow, scalarTransportFoam runs against the exact Fourier solution.

Graded quantities: the mass fraction on the lower wall at x = 5 H and 10 H, and the 1 % mixing length (where the wall value
is within 0.01 of 0.5). Wall values come from the face sample on the lower wall (lowerWall_T.xy).
Usage (repository root): python tools/plot_l6p01.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci
from l6p01_exact import conc, mixing_length

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L6/P01-binary-diffusion')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L6-P01/runs', TAG)
NYS = (20, 40, 80)
MESH = {20: '#9ec3e6', 40: '#4f8fcf', 80: '#0f2f57'}


def internal(path):
    s = gzip.open(path, 'rt').read(); i = s.index('internalField'); m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(s, i)
    j = m.end(); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(s[e], 0); e += 1
    return s[j:e - 1]


def load(ny):
    a = np.loadtxt(os.path.join(RUN, f'ny{ny}', 'lowerWall_T.xy')); x, c = a[:, 0], a[:, 1]
    o = np.argsort(x); x, c = x[o], c[o]
    k = np.where(c - 0.5 <= 0.01)[0][0]
    lmix = x[k - 1] + (0.51 - c[k - 1]) * (x[k] - x[k - 1]) / (c[k] - c[k - 1])
    return dict(x=x, c=c, c5=np.interp(5, x, c), c10=np.interp(10, x, c), c20=np.interp(20, x, c), lmix=lmix)


def main():
    R = {n: load(n) for n in NYS}
    ex = dict(c5=conc(5, 0), c10=conc(10, 0), c20=conc(20, 0), lmix=mixing_length())
    rows = [dict(run='exact (with axial diffusion)', cells='', **{k: f'{v:.5f}' for k, v in ex.items()})]
    for n, r in R.items():
        rows.append(dict(run=f'ny{n}', cells=f'{25 * n}x{n}', **{k: f'{r[k]:.5f}' for k in ex}))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# scalarTransportFoam (OpenFOAM ESI v2412), steady, linearUpwind; mass fraction of A on the lower wall at x = 5, 10, 20 H; L_mix = x/H where it is within 0.01 of 0.5\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows: print(r_)
    g = []
    for k in ('c5', 'c10'):
        f = [R[n][k] for n in NYS]; res = gci(f[2], f[1], f[0])
        g.append(dict(quantity={'c5': 'wall mass fraction at x = 5 H', 'c10': 'wall mass fraction at x = 10 H'}[k], exact=f'{ex[k]:.5f}',
                      ny20=f'{f[0]:.5f}', ny40=f'{f[1]:.5f}', ny80=f'{f[2]:.5f}', observed_order=f"{res['p']:.2f}",
                      extrapolated=f"{res['fext']:.5f}", GCI_fine_percent=f"{100 * res['gci']:.3f}"))
    with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# Meshes 500x20 / 1000x40 / 2000x80, GCI after Celik et al. 2008\n')
        w = csv.DictWriter(fh, fieldnames=list(g[0])); w.writeheader(); w.writerows(g)
    for r_ in g: print(r_)
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    xs = np.linspace(0.05, 50, 400); ax.plot(xs, [conc(x, 0) for x in xs], color=INK, lw=1.2, label='exact, lower wall')
    ax.plot(xs, [conc(x, 1) for x in xs], color=INK, lw=1.2, ls='--', label='exact, upper wall')
    for n in NYS:
        ax.plot(R[n]['x'], R[n]['c'], color=MESH[n], lw=1.8, label=f'{25 * n}×{n}, lower wall')
    ax.axhline(0.5, color=INK, lw=0.5)
    ax.set_xlabel('x / H'); ax.set_ylabel('mass fraction of A'); ax.set_xlim(0, 50); ax.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, 'l6p01-wall.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    # field of the finest run
    n = 80; T = np.array(internal(os.path.join(RUN, f'ny{n}', 'T.gz')).split(), float)
    C = np.array([v.split() for v in re.findall(r'\(([^()]+)\)', internal(os.path.join(RUN, f'ny{n}', 'C.gz')))], float)
    o = np.lexsort((C[:, 0], C[:, 1])); T = T[o].reshape(n, 25 * n); x = C[o, 0].reshape(n, 25 * n)[0]; y = C[o, 1].reshape(n, 25 * n)[:, 0]
    fig, ax = plt.subplots(figsize=(9, 1.9))
    cs = ax.contourf(x, y, T, levels=np.linspace(0, 1, 21), cmap='Blues'); ax.set_xlim(0, 50); ax.set_ylim(0, 1); ax.grid(False)
    ax.set_xlabel('x / H'); ax.set_ylabel('y / H'); cb = fig.colorbar(cs, ax=ax, fraction=0.02, pad=0.01, ticks=[0, 0.5, 1]); cb.set_label('mass fraction')
    fig.savefig(os.path.join(FIG, 'l6p01-field.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
