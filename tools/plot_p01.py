#!/usr/bin/env python3
"""Figures for L1-P01 from real data only (style guide, "Figures: how they are made").

Inputs (all committed):
  src/content/problems/L1/P01-lid-driven-cavity/data/*.csv   reference tables and run results
  cases/L1-P01/fluent-meshes/cavity_32x32.msh                 the actual mesh file (mesh figure)
  cases/L1-P01/runs/<case>/...                                OpenFOAM run output, when present (streamlines, residuals)
Outputs: src/content/problems/L1/P01-lid-driven-cavity/fig/*.svg

Run from the repository root:  python tools/plot_p01.py
"""
import csv, os, re, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L1/P01-lid-driven-cavity')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
os.makedirs(FIG, exist_ok=True)

NAVY, BLUE, ORANGE, INK, GRID = '#0f2f57', '#1f5fa8', '#d9661f', '#1d2433', '#e3e7ee'
MESH_BLUES = {64: '#9ec3e6', 128: '#4f8fcf', 256: '#0f2f57'}   # light -> dark = coarse -> fine
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#8a94a6', 'axes.labelcolor': INK,
    'xtick.color': '#4a5568', 'ytick.color': '#4a5568', 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
    'axes.titlesize': 11, 'axes.titleweight': 'bold', 'axes.titlecolor': NAVY, 'legend.frameon': False,
    'svg.fonttype': 'none', 'figure.facecolor': 'white', 'axes.facecolor': 'white',
})


def read_csv(name):
    with open(os.path.join(DATA, name), newline='') as fh:
        return list(csv.DictReader(l for l in fh if not l.startswith('#')))


def f(x):
    return float(x) if x not in ('', None) else None


def save(fig, name):
    path = os.path.join(FIG, name)
    fig.savefig(path, format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig)
    print('wrote', os.path.relpath(path, ROOT))


def run_dir():
    import glob
    sets = sorted(glob.glob(os.path.join(ROOT, 'cases/L1-P01/runs/esi-*')))
    return sets[-1] if sets else None


def centreline(Re):
    """Full 201-point centrelines on 64², 128², 256² from the latest OpenFOAM run if present (else the pilot's
    256² values at Ghia's stations), against Ghia (and Botella & Peyret at Re = 1000)."""
    import numpy as np
    rows = read_csv(f'centreline_reference_Re{Re}.csv')
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 4.2))
    y = [f(r['y']) for r in rows]; x = [f(r['x']) for r in rows]
    rd = run_dir(); label = os.path.basename(rd).replace('esi-', 'ESI ') if rd else ''
    if rd and os.path.exists(os.path.join(rd, f'Re{Re}_N256', 'centreline_vertical_U.xy')):
        for N in (64, 128, 256):
            v = np.loadtxt(os.path.join(rd, f'Re{Re}_N{N}', 'centreline_vertical_U.xy'))
            h = np.loadtxt(os.path.join(rd, f'Re{Re}_N{N}', 'centreline_horizontal_U.xy'))
            a1.plot(v[:, 1], v[:, 0], color=MESH_BLUES[N], lw=1.8, label=f'OpenFOAM {label}, {N}²')
            a2.plot(h[:, 0], h[:, 2], color=MESH_BLUES[N], lw=1.8, label=f'OpenFOAM {label}, {N}²')
    else:
        a1.plot([f(r['u_OpenFOAM_256']) for r in rows], y, '-', color=BLUE, lw=2, marker='s', ms=4, label='OpenFOAM 256² (at stations)')
        a2.plot(x, [f(r['v_OpenFOAM_256']) for r in rows], '-', color=BLUE, lw=2, marker='s', ms=4, label='OpenFOAM 256² (at stations)')
    a1.plot([f(r['u_Ghia']) for r in rows], y, 'o', mfc='white', mec=INK, ms=7, mew=1.3, ls='none', label='Ghia et al. 1982')
    a2.plot(x, [f(r['v_Ghia']) for r in rows], 'o', mfc='white', mec=INK, ms=7, mew=1.3, ls='none', label='Ghia et al. 1982')
    if 'u_Botella_Peyret' in rows[0]:
        bu = [(f(r['u_Botella_Peyret']), f(r['y'])) for r in rows if f(r['u_Botella_Peyret']) is not None]
        bv = [(f(r['x']), f(r['v_Botella_Peyret'])) for r in rows if f(r['v_Botella_Peyret']) is not None]
        a1.plot(*zip(*bu), 'D', color=ORANGE, ms=5, ls='none', label='Botella & Peyret 1998')
        a2.plot(*zip(*bv), 'D', color=ORANGE, ms=5, ls='none', label='Botella & Peyret 1998')
    a1.set(xlabel='u / U', ylabel='y / L', title=f'u on x = 0.5 L, Re = {Re}', ylim=(0, 1))
    a2.set(xlabel='x / L', ylabel='v / U', title=f'v on y = 0.5 L, Re = {Re}', xlim=(0, 1))
    a1.legend(loc='lower right', fontsize=8)
    fig.tight_layout()
    save(fig, f'p01-centreline-re{Re}.svg')


def gci_plot():
    rows = {(r['Re'], r['quantity']): r for r in read_csv('key_quantities.csv')}
    ref = {(r['Re'], r['source']): f(r['psi_min']) for r in read_csv('psi_min_reference.csv')}
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.8))
    for ax, Re in zip(axes, ('100', '1000')):
        r = rows[(Re, 'psi_min')]
        h = [1/64, 1/128, 1/256]; v = [f(r['OpenFOAM_64']), f(r['OpenFOAM_128']), f(r['OpenFOAM_256'])]
        ext = f(r['Richardson_extrapolated'])
        ax.plot(h, v, '-', color=BLUE, lw=2, zorder=2)
        for hi, vi, N in zip(h, v, (64, 128, 256)):
            ax.plot(hi, vi, 'o', color=MESH_BLUES[N], ms=8, mec='white', mew=2, zorder=3)
            ax.annotate(f'{N}²', (hi, vi), textcoords='offset points', xytext=(6, -12), fontsize=8.5, color='#4a5568')
        ax.plot([0, h[2]], [ext, v[2]], ':', color=BLUE, lw=1.5)
        ax.plot(0, ext, 's', color=NAVY, ms=7, label=f'Richardson extrapolated {ext:.6f}')
        if (Re, 'Botella & Peyret 1998') in ref:
            ax.axhline(ref[(Re, 'Botella & Peyret 1998')], color=ORANGE, lw=1.5, ls='--', label='Botella & Peyret 1998 (spectral)')
        if (Re, 'Ghia 1982') in ref:
            ax.axhline(ref[(Re, 'Ghia 1982')], color=INK, lw=1, ls='-.', label='Ghia et al. 1982')
        ax.set(xlabel='cell size h / L', ylabel='ψmin', title=f'ψmin against cell size, Re = {Re}', xlim=(-0.001, 0.0175))
        ax.legend(fontsize=8, loc='best')
    fig.tight_layout()
    save(fig, 'p01-gci.svg')


def mistakes_plot():
    rows = read_csv('mistakes_Re1000_N128.csv')
    labels = [r['case'].replace(' for momentum', '\nfor momentum').replace(' at residual', '\nat residual') for r in rows]
    du = [f(r['max_du_vs_Ghia']) for r in rows]; dv = [f(r['max_dv_vs_Ghia']) for r in rows]
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    import numpy as np
    xs = np.arange(len(rows)); w = 0.36
    b1 = ax.bar(xs - w/2 - 0.01, du, w, color=BLUE, label='max |Δu| vs Ghia')
    b2 = ax.bar(xs + w/2 + 0.01, dv, w, color=ORANGE, label='max |Δv| vs Ghia')
    for b in list(b1) + list(b2):
        ax.annotate(f'{b.get_height():.4f}', (b.get_x() + b.get_width()/2, b.get_height()), textcoords='offset points', xytext=(0, 3), ha='center', fontsize=8.5, color=INK)
    ax.axhline(0.02, color=INK, lw=1, ls='--')
    ax.annotate('pass band 0.020', (-0.45, 0.02), textcoords='offset points', xytext=(0, 4), ha='left', fontsize=8.5, color=INK)
    ax.set_xticks(xs, labels); ax.set_ylabel('max deviation (normalised by U)')
    ax.set_title('Re = 1000, 128²: same mesh and solver, one mistake each')
    ax.grid(axis='x', visible=False); ax.set_ylim(0, max(du + dv) * 1.25); ax.legend(fontsize=8.5, loc='upper right', ncols=2)
    fig.tight_layout()
    save(fig, 'p01-mistakes.svg')


def schematic():
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    ax.add_patch(Rectangle((0, 0), 1, 1, fill=False, ec=INK, lw=2))
    ax.plot([0, 1], [1, 1], color=ORANGE, lw=5, solid_capstyle='butt')
    ax.add_patch(FancyArrowPatch((0.3, 1.08), (0.7, 1.08), arrowstyle='-|>', mutation_scale=16, color=ORANGE, lw=2))
    ax.text(0.5, 1.13, 'lid: U = 1 m/s in +x', ha='center', va='bottom', color=INK, fontsize=10)
    ax.plot([0.5, 0.5], [0, 1], ls='--', color=BLUE, lw=1.4); ax.plot([0, 1], [0.5, 0.5], ls='--', color=BLUE, lw=1.4)
    ax.text(0.52, 0.06, 'x = 0.5 L', color=BLUE, fontsize=9, rotation=90, va='bottom')
    ax.text(0.04, 0.52, 'y = 0.5 L', color=BLUE, fontsize=9)
    ax.text(-0.04, 0.5, 'walls: no slip', rotation=90, ha='right', va='center', fontsize=9, color='#4a5568')
    ax.text(1.04, 0.5, 'walls: no slip', rotation=270, ha='left', va='center', fontsize=9, color='#4a5568')
    ax.text(0.5, -0.04, 'walls: no slip', ha='center', va='top', fontsize=9, color='#4a5568')
    ax.annotate('', (0, -0.16), (1, -0.16), arrowprops=dict(arrowstyle='<->', color='#4a5568'))
    ax.text(0.5, -0.19, 'L = 1 m', ha='center', va='top', fontsize=9, color='#4a5568')
    ax.plot(0, 0, 'o', color=INK, ms=4); ax.text(0.02, 0.02, '(0, 0)', fontsize=8, color='#4a5568')
    ax.set_xlim(-0.15, 1.15); ax.set_ylim(-0.27, 1.22); ax.set_aspect('equal'); ax.axis('off')
    save(fig, 'p01-schematic.svg')


def mesh_plot(path=os.path.join(ROOT, 'cases/L1-P01/fluent-meshes/cavity_32x32.msh')):
    """Read node coordinates and face connectivity from the ASCII Fluent mesh and draw every face."""
    txt = open(path).read()
    nodes_m = re.search(r'\(10 \(1 [0-9a-f]+ [0-9a-f]+ 1 2\)\s*\(([^)]*)\)', txt)
    pts = [tuple(map(float, l.split())) for l in nodes_m.group(1).strip().splitlines()]
    from matplotlib.collections import LineCollection
    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    inner, wall, lid = [], [], []
    for m in re.finditer(r'\(13 \((\w+) (\w+) (\w+) (\w+) (\w+)\)\s*\(([^)]*)\)', txt):
        btype = int(m.group(4), 16)
        segs = []
        for line in m.group(6).strip().splitlines():
            n = [int(t, 16) for t in line.split()]
            segs.append([pts[n[0]-1], pts[n[1]-1]])
        if btype == 2: inner += segs
        elif all(a[1] > 0.999 and b[1] > 0.999 for a, b in segs): lid += segs
        else: wall += segs
    ax.add_collection(LineCollection(inner, colors='#aab4c5', linewidths=0.7))
    ax.add_collection(LineCollection(wall, colors=INK, linewidths=1.8))
    ax.add_collection(LineCollection(lid, colors=ORANGE, linewidths=3))
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.02)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title('32² uniform mesh (orange: lid)', color=NAVY)
    save(fig, 'p01-mesh.svg')


def run_figures():
    """Streamlines and residuals from OpenFOAM output in cases/L1-P01/runs/, if a run has been done (tools/run_p01.sh)."""
    runs = os.path.join(ROOT, 'cases/L1-P01/runs')
    if not os.path.isdir(runs):
        print('no run output in cases/L1-P01/runs: streamline and residual figures stay "pending run"')
        return
    import p01_run_figures  # noqa: E402  (tools/p01_run_figures.py)
    p01_run_figures.main(runs, FIG, DATA)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    centreline(100); centreline(1000); gci_plot(); mistakes_plot(); schematic(); mesh_plot(); run_figures()
