#!/usr/bin/env python3
"""L5-P02: 2D rising bubble (FEATFLOW bubble benchmark, test case 1), interFoam runs against the benchmark quantities.

Bubble = region where alpha.bubble > 0 weighted by alpha (VOF): area A = int(alpha) dA, y_c = int(alpha y) / A,
v_c = int(alpha v) / A (from the volFieldValue function object at every time step).
Circularity = P_a / P_b with P_a = 2 sqrt(pi A) (perimeter of the area-equivalent circle) and P_b the length of the
alpha = 0.5 contour in the written fields (every 0.02).
Reference: the finest-level quantity file of each group (cases/L5-P02/featflow/, see README there).
Usage (repository root): python tools/plot_l5p02.py [esi-v2412]
"""
import csv, glob, gzip, os, re, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L5/P02-rising-bubble')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L5-P02/runs', TAG)
SRC = 'runs/L5-P02-foundation' if TAG.startswith('foundation') else 'runs/L5-P02'   # working runs (tools/run_l5p02*.sh)
REFD = os.path.join(ROOT, 'cases/L5-P02/featflow')
GROUPS = {'c1g1l7': 'TP2D (TU Dortmund)', 'c1g2l3': 'FreeLIFE (EPFL)', 'c1g3l4': 'MooNMD (Magdeburg)'}
NS = (1, 2, 4)
MESH = {1: '#9ec3e6', 2: '#4f8fcf', 4: '#0f2f57'}
DZ = 0.01


def alpha_binary(path, n):
    b = open(path, 'rb').read()
    m = re.search(rb'internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(', b)
    k = int(m.group(1)); assert k == n, (k, n)
    return np.frombuffer(b[m.end():m.end() + 8 * k], dtype='<f8')


def perimeter(a, nx, ny):
    x = (np.arange(nx) + 0.5) / nx; y = 2 * (np.arange(ny) + 0.5) / ny
    fig, ax = plt.subplots(); cs = ax.contour(x, y, a.reshape(ny, nx), levels=[0.5]); plt.close(fig)
    L = 0.0
    for seg in cs.allsegs[0]:
        L += np.sum(np.hypot(np.diff(seg[:, 0]), np.diff(seg[:, 1])))
    return L, cs.allsegs[0]


def collect(n):
    src = os.path.join(ROOT, f'{SRC}/N{n}')
    nx, ny = 40 * n, 80 * n
    q = np.loadtxt(glob.glob(f'{src}/postProcessing/bubble/*/volFieldValue.dat')[0])
    t, A, ay, av = q[:, 0], q[:, 1] / DZ, q[:, 2] / DZ, q[:, 3] / DZ
    times = sorted((d for d in os.listdir(src) if re.fullmatch(r'[0-9.e-]+', d) and d != '0'), key=float)
    circ, shapes = [], {}
    for d in times:
        a = alpha_binary(f'{src}/{d}/alpha.bubble', nx * ny)
        Pb, segs = perimeter(a, nx, ny); Aa = a.sum() / (nx * ny) * 2.0
        circ.append((float(d), 2 * np.sqrt(np.pi * Aa) / Pb))
        if abs(float(d) - 3) < 1e-9: shapes[3] = segs
    dst = os.path.join(RUN, f'N{n}'); os.makedirs(dst, exist_ok=True)
    with gzip.open(f'{dst}/history.csv.gz', 'wt') as fh:
        fh.write('t,area,y_c,v_c\n')
        for i in range(len(t)): fh.write(f'{t[i]:.7f},{A[i]:.9e},{ay[i] / A[i]:.9e},{av[i] / A[i]:.9e}\n')
    with open(f'{dst}/circularity.csv', 'w') as fh:
        fh.write('t,circularity\n'); fh.writelines(f'{a:.4f},{b:.6f}\n' for a, b in circ)
    with open(f'{dst}/shape_t3.csv', 'w') as fh:
        fh.write('x,y\n')
        for s in shapes.get(3, []):
            fh.writelines(f'{p[0]:.6f},{p[1]:.6f}\n' for p in s); fh.write('nan,nan\n')
    with open(os.path.join(src, 'log.solver'), 'rb') as a_, gzip.open(f'{dst}/log.solver.gz', 'wb') as b_:
        b_.write(a_.read()[-200000:])
    shutil.copy(f'{src}/log.checkMesh', dst)


def peak(t, f, fn):
    i = fn(f)
    if 0 < i < len(f) - 1:                    # parabola through three points
        y0, y1, y2 = f[i - 1:i + 2]; x0, x1, x2 = t[i - 1:i + 2]
        den = (x0 - x1) * (x0 - x2) * (x1 - x2); A = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / den
        B = (x2 * x2 * (y0 - y1) + x1 * x1 * (y2 - y0) + x0 * x0 * (y1 - y2)) / den; C = y1 - A * x1 ** 2 - B * x1
        tp = -B / (2 * A); return tp, A * tp ** 2 + B * tp + C
    return t[i], f[i]


def quantities(t, c_t, c, y, v):
    tc, cmin = peak(c_t, c, np.argmin); tv, vmax = peak(t, v, np.argmax)
    return dict(c_min=cmin, t_c_min=tc, v_max=vmax, t_v_max=tv, y_c_t3=np.interp(3.0, t, y))


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    have = [n for n in NS if os.path.exists(os.path.join(ROOT, f'{SRC}/N{n}/log.solver'))
            and 'End' in open(os.path.join(ROOT, f'{SRC}/N{n}/log.solver')).read()[-200:]]
    if TAG == 'esi-v2412' or TAG.startswith('foundation'):
        for n in have: collect(n)
    ref, R, H = {}, {}, {}
    for g, name in GROUPS.items():
        a = np.loadtxt(os.path.join(REFD, g + '.txt')); ref[g] = a
        R[name] = quantities(a[:, 0], a[:, 0], a[:, 2], a[:, 3], a[:, 4])
    for n in have:
        h = np.genfromtxt(gzip.open(os.path.join(RUN, f'N{n}', 'history.csv.gz'), 'rt'), delimiter=',', names=True)
        c = np.genfromtxt(os.path.join(RUN, f'N{n}', 'circularity.csv'), delimiter=',', names=True)
        H[n] = (h, c); R[f'N{n}'] = quantities(h['t'], c['t'], c['circularity'], h['y_c'], h['v_c'])
    keys = ('c_min', 't_c_min', 'v_max', 't_v_max', 'y_c_t3')
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# Benchmark quantities, test case 1. Reference rows from the finest-level files of the FEATFLOW bubble benchmark page (extrema located by a parabola through 3 points); runs: interFoam (OpenFOAM ESI v2412); circularity from fields written every 0.02\n')
        w = csv.writer(fh); w.writerow(('run', 'cells') + keys)
        for k, r in R.items():
            n = int(k[1:]) if k.startswith('N') else None
            w.writerow((k, (40 * n) * (80 * n) if n else '') + tuple(f'{r[q]:.4f}' for q in keys))
    for k, r in R.items(): print(k, {q: round(r[q], 4) for q in keys})
    fine = [n for n in (1, 2, 4) if n in have]
    if len(fine) == 3:
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write('# Meshes 40 x 80 / 80 x 160 / 160 x 320 (refinement ratio 2); GCI after Celik et al. 2008; reference = TP2D finest level\n')
            fh.write('quantity,reference,N1,N2,N4,observed_order,extrapolated,GCI_fine_percent\n')
            for q in ('c_min', 'v_max', 'y_c_t3'):
                f = [R[f'N{n}'][q] for n in fine]; g = gci(f[2], f[1], f[0])
                fh.write(f"{q},{R[GROUPS['c1g1l7']][q]:.4f},{f[0]:.4f},{f[1]:.4f},{f[2]:.4f},{g['p']:.2f},{g['fext']:.4f},{100 * g['gci']:.3f}\n")
                print(q, g)
    a = ref['c1g1l7']
    for col, name, lab in ((4, 'velocity', 'rise velocity v_c'), (2, 'circularity', 'circularity'), (3, 'centre', 'centre of mass y_c')):
        fig, ax = plt.subplots(figsize=(6.4, 3.6))
        ax.plot(a[:, 0], a[:, col], color=ORANGE, lw=2.4, label='benchmark, TP2D finest level')
        for n, (h, c) in H.items():
            if col == 2: ax.plot(c['t'], c['circularity'], color=MESH[n], lw=1.4, label=f'{40 * n} × {80 * n}')
            else: ax.plot(h['t'], h['v_c' if col == 4 else 'y_c'], color=MESH[n], lw=1.4, label=f'{40 * n} × {80 * n}')
        ax.set_xlabel('t'); ax.set_ylabel(lab); ax.set_xlim(0, 3); ax.legend(frameon=False, fontsize=8)
        fig.savefig(os.path.join(FIG, f'l5p02-{name}.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    fig, ax = plt.subplots(figsize=(3.2, 5.2))
    for n in H:
        s = np.genfromtxt(os.path.join(RUN, f'N{n}', 'shape_t3.csv'), delimiter=',', names=True)
        ax.plot(s['x'], s['y'], color=MESH[n], lw=1.4, label=f'{40 * n} × {80 * n}')
    ax.set_aspect('equal'); ax.set_xlim(0, 1); ax.set_ylim(0.6, 1.5); ax.set_xlabel('x'); ax.set_ylabel('y'); ax.legend(frameon=False, fontsize=7, loc='lower center')
    fig.savefig(os.path.join(FIG, 'l5p02-shape.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
