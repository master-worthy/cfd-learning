#!/usr/bin/env python3
"""L5-P01: 2D dam break (square column, n^2 = 1), interFoam front position against Martin & Moyce (1952), Part IV, table 1.

Front: the largest x of a floor cell (first cell row) with alpha.water >= 0.5, interpolated linearly between that cell and
the next one to the alpha = 0.5 point. Z = z / a, T = t sqrt(g / a) (n = 1).
The experiment could not record the start of motion; its times are normalised so that T = 0.80 at Z = 1.44 (table 1, note).
So the runs are shown two ways: raw (t = 0 at release) and shifted in time to T = 0.80 at Z = 1.44, like the experiment.
Usage (repository root): python tools/plot_l5p01.py [esi-v2412]
"""
import csv, gzip, os, re, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L5/P01-dam-break')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L5-P01/runs', TAG)
SRC = 'runs/L5-P01-foundation' if TAG.startswith('foundation') else 'runs/L5-P01'   # working runs (tools/run_l5p01*.sh)
A, G = 0.05715, 9.81
NS = (1, 2, 4)
MESH = {1: '#9ec3e6', 2: '#4f8fcf', 4: '#0f2f57'}
# Martin & Moyce (1952) Part IV, table 1, mean columns (Z, T); read from the printed table (opened 2026-12-09)
MM_225 = [(1.11, 0.43), (1.22, 0.62), (1.44, 0.80), (1.67, 0.97), (1.89, 1.14), (2.11, 1.29), (2.33, 1.45), (2.56, 1.62), (2.78, 1.76),
          (3.00, 1.93), (3.22, 2.07), (3.44, 2.24), (3.67, 2.40), (3.89, 2.54), (4.11, 2.71), (4.33, 2.87), (4.56, 3.04), (4.78, 3.21),
          (4.89, 3.29), (5.0, 3.32)]
MM_450 = [(1.22, 0.58), (1.44, 0.80), (1.89, 1.19), (2.56, 1.66), (3.00, 1.94), (3.44, 2.17), (3.89, 2.38), (4.56, 2.85), (5.0, 3.19),
          (5.5, 3.37)]


def alpha_binary(path, n):
    b = open(path, 'rb').read()
    m = re.search(rb'internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(', b)
    if m is None:                                           # uniform field (should not happen after setFields)
        return None
    k = int(m.group(1)); assert k == n
    return np.frombuffer(b[m.end():m.end() + 8 * k], dtype='<f8')


def front(a_row, dx):
    wet = np.where(a_row >= 0.5)[0]
    if len(wet) == 0: return 0.0
    i = wet.max()
    if i + 1 >= len(a_row): return (i + 0.5) * dx
    a0, a1 = a_row[i], a_row[i + 1]
    return (i + 0.5 + (a0 - 0.5) / (a0 - a1)) * dx


def collect(n):
    src = os.path.join(ROOT, f'{SRC}/N{n}')
    nx, ny = 120 * n, 40 * n; dx = 6 * A / nx
    times = sorted((d for d in os.listdir(src) if re.fullmatch(r'[0-9.e-]+', d)), key=float)
    rows = [(0.0, A)]
    for d in times:
        if float(d) == 0: continue
        a = alpha_binary(f'{src}/{d}/alpha.water', nx * ny)
        rows.append((float(d), front(a[:nx], dx)))
    dst = os.path.join(RUN, f'N{n}'); os.makedirs(dst, exist_ok=True)
    with open(f'{dst}/front.csv', 'w') as fh:
        fh.write('t_s,z_m,T,Z\n'); fh.writelines(f'{t:.5f},{z:.6f},{t * np.sqrt(G / A):.5f},{z / A:.5f}\n' for t, z in rows)
    with open(os.path.join(src, 'log.solver'), 'rb') as a_, gzip.open(f'{dst}/log.solver.gz', 'wb') as b_:
        b_.write(a_.read()[-200000:])
    shutil.copy(f'{src}/log.checkMesh', dst)


def t_at(T, Z, z0):
    """T at which the front first reaches Z = z0 (linear interpolation)."""
    i = np.argmax(Z >= z0)
    return T[i - 1] + (z0 - Z[i - 1]) * (T[i] - T[i - 1]) / (Z[i] - Z[i - 1])


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    have = [n for n in NS if os.path.exists(os.path.join(ROOT, f'{SRC}/N{n}/log.solver'))
            and 'End' in open(os.path.join(ROOT, f'{SRC}/N{n}/log.solver')).read()[-200:]]
    if TAG == 'esi-v2412' or TAG.startswith('foundation'):
        for n in have: collect(n)
    with open(os.path.join(DATA, 'martin_moyce_table1.csv'), 'w') as fh:
        fh.write('# Martin & Moyce (1952) Part IV table 1 (n2 = 1): mean T = t sqrt(g/a) at each Z = z/a; T normalised to 0.80 at Z = 1.44 in the experiment\n')
        fh.write('Z,T_a_2.25in,T_a_4.5in\n')
        d450 = dict(MM_450)
        for z, t in MM_225: fh.write(f"{z},{t},{d450.get(z, '')}\n")
        for z, t in MM_450:
            if z not in dict(MM_225): fh.write(f'{z},,{t}\n')
    R = {}
    for n in have:
        f = np.genfromtxt(os.path.join(RUN, f'N{n}', 'front.csv'), delimiter=',', names=True)
        T, Z = f['T'], f['Z']; shift = 0.80 - t_at(T, Z, 1.44)
        R[n] = dict(T=T, Z=Z, shift=shift, t2=t_at(T, Z, 2.0), t3=t_at(T, Z, 3.0), t4=t_at(T, Z, 4.0),
                    t3s=t_at(T, Z, 3.0) + shift, t4s=t_at(T, Z, 4.0) + shift, t5s=t_at(T, Z, 5.0) + shift,
                    U=np.polyfit(T[(Z > 3) & (Z < 5)], Z[(Z > 3) & (Z < 5)], 1)[0])
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# interFoam (OpenFOAM ESI v2412); T_at_Z = T when the front reaches Z (raw: t = 0 at release); shift = time shift that puts T = 0.80 at Z = 1.44 as in the experiment; shifted values comparable with the table; U = mean front speed dZ/dT for 3 < Z < 5\n')
        w = csv.writer(fh); w.writerow(('run', 'cells_per_a', 'T_at_Z3_raw', 'shift', 'T_at_Z3_shifted', 'T_at_Z4_shifted', 'T_at_Z5_shifted', 'front_speed_U'))
        w.writerow(('experiment a = 2.25 in', '', '', '', '1.93', f"{np.interp(4.0, *zip(*MM_225)):.2f}", '3.32', f"{np.polyfit([t for z, t in MM_225 if 3 <= z <= 5], [z for z, t in MM_225 if 3 <= z <= 5], 1)[0]:.3f}"))
        w.writerow(('experiment a = 4.5 in', '', '', '', '1.94', f"{np.interp(4.0, *zip(*MM_450)):.2f}", f"{np.interp(5.0, *zip(*MM_450)):.2f}", f"{np.polyfit([t for z, t in MM_450 if 3 <= z <= 5.5], [z for z, t in MM_450 if 3 <= z <= 5.5], 1)[0]:.3f}"))
        for n, r in R.items():
            w.writerow((f'N{n}', 20 * n, f"{r['t3']:.3f}", f"{r['shift']:.3f}", f"{r['t3s']:.3f}", f"{r['t4s']:.3f}", f"{r['t5s']:.3f}", f"{r['U']:.3f}"))
    for n, r in R.items(): print(n, {k: round(v, 3) for k, v in r.items() if k not in ('T', 'Z')})
    for name, shifted in (('shifted', True), ('raw', False)):
        fig, ax = plt.subplots(figsize=(6.4, 4))
        for n, r in R.items():
            ax.plot(r['T'] + (r['shift'] if shifted else 0), r['Z'], color=MESH[n], lw=1.6, label=f'interFoam, {20 * n} cells per a')
        ax.plot(*zip(*[(t, z) for z, t in MM_225]), 'o', color=ORANGE, ms=5, label='experiment, a = 2¼ in (mean)')
        ax.plot(*zip(*[(t, z) for z, t in MM_450]), 's', mfc='white', mec=ORANGE, ms=5, label='experiment, a = 4½ in (mean)')
        ax.set_xlabel('T = t √(g/a)' + (' (runs shifted: T = 0.80 at Z = 1.44)' if shifted else ' (runs: t = 0 at release)')); ax.set_ylabel('Z = z/a')
        ax.set_xlim(0, 3.6); ax.set_ylim(1, 6); ax.legend(frameon=False, fontsize=8)
        fig.savefig(os.path.join(FIG, f'l5p01-front-{name}.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    src = os.path.join(ROOT, 'runs/L5-P01/N4')
    if os.path.isdir(src):                                  # free-surface snapshots (finest mesh, needs the run directory)
        nx, ny = 480, 160
        x = (np.arange(nx) + 0.5) / nx * 6; y = (np.arange(ny) + 0.5) / ny * 2
        times = sorted((d for d in os.listdir(src) if re.fullmatch(r'[0-9.e-]+', d) and float(d) > 0), key=float)
        fig, ax = plt.subplots(figsize=(7.5, 2.9))
        for Tq, col in ((0.0, '#c6dbef'), (1.0, '#9ec3e6'), (2.0, '#4f8fcf'), (3.0, '#0f2f57')):
            if Tq == 0: ax.plot([0, 1, 1], [1, 1, 0], color=col, lw=1.8, label='T = 0'); continue
            d = min(times, key=lambda d: abs(float(d) * np.sqrt(G / A) - Tq))
            a = alpha_binary(f'{src}/{d}/alpha.water', nx * ny).reshape(ny, nx)
            cs = ax.contour(x, y, a, levels=[0.5], colors=[col], linewidths=1.8)
            ax.plot([], [], color=col, lw=1.8, label=f'T = {float(d) * np.sqrt(G / A):.2f}')
        ax.set_aspect('equal'); ax.set_xlim(0, 6); ax.set_ylim(0, 1.2); ax.set_xlabel('x / a'); ax.set_ylabel('y / a'); ax.legend(frameon=False, fontsize=8)
        fig.savefig(os.path.join(FIG, 'l5p01-surface.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
