#!/usr/bin/env python3
"""Streamlines, residual history and key quantities for L1-P01 from OpenFOAM run output
(cases/L1-P01/runs/<solver-version>/Re<Re>_N<N>/). Called by tools/plot_p01.py; also runnable alone:
  python tools/p01_run_figures.py cases/L1-P01/runs src/content/problems/L1/P01-lid-driven-cavity/fig
psi follows the pilot's method: psi(x, y) = integral of u dy from the bottom wall (midpoint rule on cell centres),
psi = 0 on the walls; psi_min and the vortex centre from a quadratic fit around the discrete minimum."""
import csv, glob, gzip, math, os, re, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

NAVY, BLUE, ORANGE, INK = '#0f2f57', '#1f5fa8', '#d9661f', '#1d2433'


def load(case_dir, N):
    with gzip.open(os.path.join(case_dir, 'U_cells.csv.gz'), 'rt') as fh:
        rows = list(csv.DictReader(fh))
    U = np.array([float(r['Ux']) for r in rows]).reshape(N, N)   # [j, i]
    V = np.array([float(r['Uy']) for r in rows]).reshape(N, N)
    return U, V


def psi_field(U, N):
    h = 1.0 / N
    # psi at cell centres: integrate u from y=0 (wall, psi=0) up to the cell centre
    psi = np.cumsum(U, axis=0) * h - 0.5 * U * h
    return psi


def vortex(psi, N):
    j, i = np.unravel_index(np.argmin(psi), psi.shape)
    h = 1.0 / N
    def fit(a, b, c):
        den = a - 2 * b + c
        return (0.0, b) if den == 0 else ((a - c) / (2 * den), b - (a - c) ** 2 / (8 * den))
    dx, vx = fit(psi[j, i-1], psi[j, i], psi[j, i+1])
    dy, vy = fit(psi[j-1, i], psi[j, i], psi[j+1, i])
    return min(vx, vy), (i + 0.5 + dx) * h, (j + 0.5 + dy) * h


def centre_lines(U, V, N):
    """u on x = 0.5 and v on y = 0.5 by linear interpolation between the two central cell columns/rows."""
    m = N // 2
    u_line = 0.5 * (U[:, m-1] + U[:, m]); v_line = 0.5 * (V[m-1, :] + V[m, :])
    return u_line, v_line


def residuals(log):
    it, rp, ru = [], [], []
    cur = None
    for line in open(log):
        mt = re.match(r'^Time = (\d+)', line)
        if mt: cur = int(mt.group(1)); continue
        mm = re.search(r'Solving for (Ux|p), Initial residual = ([0-9.eE+-]+)', line)
        if mm and cur is not None:
            if mm.group(1) == 'Ux': it.append(cur); ru.append(float(mm.group(2)))
            elif len(rp) < len(it): rp.append(float(mm.group(2)))
    n = min(len(it), len(rp))
    return it[:n], ru[:n], rp[:n]


def main(runs_root, fig_dir, data_dir=None):
    sets = sorted(glob.glob(os.path.join(runs_root, '*')))
    if not sets: return
    run = sets[-1]; tag = os.path.basename(run); label = tag.replace('esi-', 'ESI ')
    print('using runs', tag)
    results = {}
    for d in sorted(glob.glob(os.path.join(run, 'Re*_N*'))):
        Re, N = map(int, re.findall(r'Re(\d+)_N(\d+)', d)[0])
        if not os.path.exists(os.path.join(d, 'U_cells.csv.gz')): continue
        U, V = load(d, N); psi = psi_field(U, N)
        pmin, xc, yc = vortex(psi, N)
        ul, vl = centre_lines(U, V, N)
        conv = re.search(r'converged in (\d+)', open(os.path.join(d, 'log.simpleFoam')).read())
        results[(Re, N)] = dict(psi_min=pmin, xc=xc, yc=yc, u_min=ul.min(), v_max=vl.max(), v_min=vl.min(),
                                iters=int(conv.group(1)) if conv else None, U=U, V=V, psi=psi)
    # streamlines from the finest available field at each Re
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.6))
    for ax, Re in zip(axes, (100, 1000)):
        Ns = sorted(N for (r, N) in results if r == Re)
        if not Ns: ax.axis('off'); continue
        N = 256 if 256 in Ns else Ns[-1]; r = results[(Re, N)]
        x = (np.arange(N) + 0.5) / N
        lv_main = np.linspace(r['psi'].min(), 0, 14)[:-1]
        pos = r['psi'][r['psi'] > 0]
        ax.contour(x, x, r['psi'], levels=lv_main, colors=BLUE, linewidths=1.0, linestyles='solid')
        if pos.size:
            mx = pos.max()
            ax.contour(x, x, r['psi'], levels=mx * np.array([0.02, 0.1, 0.3, 0.6, 0.9]), colors=ORANGE, linewidths=1.0, linestyles='solid')
        ax.plot(r['xc'], r['yc'], '+', color=NAVY, ms=10, mew=2)
        ax.set_aspect('equal'); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_title(f'Re = {Re}, {N}²: centre ({r["xc"]:.4f}, {r["yc"]:.4f})', fontsize=10, color=NAVY)
        ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1]); ax.set_xlabel('x / L'); ax.set_ylabel('y / L')
    fig.suptitle(f'Streamlines from the OpenFOAM {label} velocity field (blue: primary vortex, orange: corner eddies)', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(fig_dir, 'p01-streamlines.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote p01-streamlines.svg')
    # residuals, Re 1000 on 128
    log = os.path.join(run, 'Re1000_N128', 'log.simpleFoam')
    if os.path.exists(log):
        it, ru, rp = residuals(log)
        fig, ax = plt.subplots(figsize=(7.2, 3.6))
        ax.semilogy(it, ru, color=BLUE, lw=1.6, label='Ux, initial residual')
        ax.semilogy(it, rp, color=ORANGE, lw=1.6, label='p, initial residual')
        ax.axhline(1e-6, color=ORANGE, ls='--', lw=1); ax.annotate('p target 1e-6', (it[-1], 1e-6), xytext=(-4, 4), textcoords='offset points', ha='right', fontsize=8.5)
        ax.axhline(1e-7, color=BLUE, ls='--', lw=1); ax.annotate('U target 1e-7', (0, 1e-7), xytext=(4, 4), textcoords='offset points', ha='left', fontsize=8.5)
        ax.set(xlabel='SIMPLEC iteration', ylabel='initial residual', title=f'Re = 1000, 128², OpenFOAM {label}')
        ax.legend(frameon=False, fontsize=8.5); fig.tight_layout()
        fig.savefig(os.path.join(fig_dir, 'p01-residuals.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
        print('wrote p01-residuals.svg')
    if data_dir:
        out = os.path.join(data_dir, f'run_{tag}.csv')
        with open(out, 'w') as fh:
            fh.write(f'# OpenFOAM {tag} runs of the downloadable ESI cases (tools/run_p01.sh), post-processed by tools/p01_run_figures.py\n')
            fh.write('Re,N,psi_min,vortex_x,vortex_y,u_min,v_max,v_min,iterations\n')
            for (Re, N), r in sorted(results.items()):
                fh.write(f"{Re},{N},{r['psi_min']:.6f},{r['xc']:.4f},{r['yc']:.4f},{r['u_min']:.6f},{r['v_max']:.6f},{r['v_min']:.6f},{r['iters'] or ''}\n")
        print('wrote', out)
    return results


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
