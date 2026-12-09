#!/usr/bin/env python3
"""L3-P02: differentially heated square cavity (de Vahl Davis benchmark), OpenFOAM results against the reference Nu.

Units: L = 1, Delta T = 1, alpha = 1, so velocities are in alpha/L and Nu = mean of -dT/dx on the hot wall.
Nu is taken from the wall-adjacent cells as (T_wall - T_P)/(dx/2), the same gradient the solver uses for the wall flux.
Steps: (1) copy the latest fields of runs/L3-P02/<Ra>_<n> (made by tools/run_l3p02.sh) into cases/L3-P02/runs/<tag>,
(2) tabulate and run a GCI on Nu, (3) draw the figures.
Usage (repository root): python tools/plot_l3p02.py [esi-v2412 | foundation-v13]
"""
import csv, glob, gzip, os, re, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L3/P02-heated-cavity')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L3-P02/runs', TAG)
RAS = ['Ra1e3', 'Ra1e4', 'Ra1e5', 'Ra1e6']
MESHES = (40, 80, 160)
MESH = {40: '#9ec3e6', 80: '#4f8fcf', 160: '#0f2f57'}
# Mean Nu, extrapolated reference values as quoted in Gjesdal, Wasberg & Andreassen, arXiv:physics/0305049, Table 1
REF = {'Ra1e4': dict(hortmann=2.245, devahl=2.243), 'Ra1e5': dict(hortmann=4.522, devahl=4.519), 'Ra1e6': dict(hortmann=8.825, devahl=8.800)}


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig); print('wrote fig/' + name)


def internal(path, vec):
    s = open(path).read(); i = s.index('internalField'); m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(s, i)
    j = m.end(); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(s[e], 0); e += 1
    body = s[j:e - 1]
    if vec:
        return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', body)])
    return np.array([float(x) for x in body.split()])


def collect():
    for src in sorted(glob.glob(os.path.join(ROOT, 'runs/L3-P02/Ra*_*'))):
        ts = [t for t in os.listdir(src) if re.fullmatch(r'[0-9.e+-]+', t) and t != '0']
        if not ts or not os.path.exists(os.path.join(src, max(ts, key=float), 'C')):
            continue
        t = max(ts, key=float); dst = os.path.join(RUN, os.path.basename(src)); os.makedirs(dst, exist_ok=True)
        for f in ('T', 'U', 'C'):
            shutil.copy(os.path.join(src, t, f), dst)
        for f in glob.glob(os.path.join(src, f'postProcessing/sampleLines/{t}/*.xy')):
            shutil.copy(f, dst)
        with open(os.path.join(src, 'log.solver'), 'rb') as a, open(os.path.join(dst, 'log.solver.gz'), 'wb') as raw:
            with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0) as b:
                b.write(a.read())


def load(ra, n):
    d = os.path.join(RUN, f'{ra}_{n}')
    T = internal(f'{d}/T', False); U = internal(f'{d}/U', True); C = internal(f'{d}/C', True)
    o = np.lexsort((C[:, 0], C[:, 1]))          # rows = y, columns = x
    T, U, C = T[o].reshape(n, n), U[o].reshape(n, n, 3), C[o].reshape(n, n, 3)
    dx = 1.0 / n
    nu_hot = np.mean((1 - T[:, 0]) / (dx / 2)); nu_cold = np.mean(T[:, -1] / (dx / 2))
    if TAG.startswith('foundation'):
        # Foundation runs (tools/run_l3p02_foundation.sh): scaled properties, u* = 1000 u; graphUniform columns distance, Ux, Uy, Uz, T
        U = U * 1000
        def line(tag):
            a = np.loadtxt(glob.glob(f'{d}/postProcessing/graphUniform(start=({tag}*/*/*.xy')[0])
            return np.column_stack((a[:, 0], a[:, 4], 1000 * a[:, 1:4]))
        v, h = line('0.500.05)'), line('00.50.05)')
    else:
        v = np.loadtxt(glob.glob(f'{d}/vertical_*.xy')[0]); h = np.loadtxt(glob.glob(f'{d}/horizontal_*.xy')[0])  # coord, T, Ux, Uy, Uz
    iu, iv = np.argmax(v[:, 2]), np.argmax(h[:, 3])
    with gzip.open(f'{d}/log.solver.gz', 'rt') as fh:
        m = re.search(r'converged in (\d+)', fh.read())
    return dict(T=T, U=U, C=C, v=v, h=h, nu_hot=nu_hot, nu_cold=nu_cold, umax=v[iu, 2], y_umax=v[iu, 0],
                vmax=h[iv, 3], x_vmax=h[iv, 0], iterations=int(m.group(1)) if m else None)


def tables(R):
    rows = []
    for ra in RAS:
        for n in MESHES:
            if (ra, n) not in R:
                continue
            r = R[(ra, n)]; ref = REF.get(ra, {}).get('hortmann')
            rows.append(dict(case=ra, cells_per_side=n, nu_hot=f"{r['nu_hot']:.5f}", nu_cold=f"{r['nu_cold']:.5f}",
                             nu_error_vs_hortmann_pct=f"{100 * (r['nu_hot'] / ref - 1):.2f}" if ref else '',
                             umax=f"{r['umax']:.4f}", y_at_umax=f"{r['y_umax']:.4f}", vmax=f"{r['vmax']:.4f}", x_at_vmax=f"{r['x_vmax']:.4f}",
                             simple_iterations=r['iterations']))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print('wrote data/run_' + TAG + '.csv')
    g = []
    for ra in RAS:
        if all((ra, n) in R for n in MESHES):
            f = [R[(ra, n)]['nu_hot'] for n in MESHES]
            res = gci(f[2], f[1], f[0])
            g.append(dict(case=f'Ra = {ra[2:]}', reference=REF.get(ra, {}).get('hortmann', ''), n40=f'{f[0]:.5f}', n80=f'{f[1]:.5f}', n160=f'{f[2]:.5f}',
                          observed_order=f"{res['p']:.2f}", extrapolated=f"{res['fext']:.5f}", GCI_fine_percent=f"{100 * res['gci']:.3f}"))
    if g:
        with open(os.path.join(DATA, f'gci_nu_{TAG}.csv'), 'w', newline='') as fh:
            fh.write('# Mean Nu on the hot wall, uniform meshes 40/80/160 cells per side, GCI after Celik et al. 2008; reference = extrapolated Hortmann et al. value (arXiv:physics/0305049 Table 1)\n')
            w = csv.DictWriter(fh, fieldnames=list(g[0])); w.writeheader(); w.writerows(g)
        print('wrote data/gci_nu_' + TAG + '.csv')
    with open(os.path.join(DATA, 'reference_nu.csv'), 'w', newline='') as fh:
        fh.write('# Mean Nusselt number, square cavity, Pr = 0.71. Extrapolated reference values as quoted in\n'
                 '# T. Gjesdal, C. E. Wasberg, O. Andreassen, Spectral element simulations of buoyancy-driven flow, arXiv:physics/0305049 (2003), Table 1\n')
        fh.write('Ra,Nu_Hortmann_et_al_1990,Nu_de_Vahl_Davis_1983\n')
        for ra in ('Ra1e4', 'Ra1e5', 'Ra1e6'):
            fh.write(f"{ra[2:]},{REF[ra]['hortmann']},{REF[ra]['devahl']}\n")


def fields_fig(R, n):
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.1))
    for ax, ra in zip(axs, RAS):
        r = R[(ra, n)]; x, y = r['C'][0, :, 0], r['C'][:, 0, 1]
        cs = ax.contourf(x, y, r['T'], levels=np.linspace(0, 1, 11), cmap='RdBu_r')
        ax.contour(x, y, r['T'], levels=np.linspace(0.1, 0.9, 9), colors='white', linewidths=0.4)
        ax.streamplot(x, y, r['U'][:, :, 0], r['U'][:, :, 1], color=INK, linewidth=0.6, density=0.7, arrowsize=0.6)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect('equal'); ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
        ax.set_title(f'Ra = 10$^{ra[-1]}$, Nu = {r["nu_hot"]:.3f}', fontsize=10)
    cb = fig.colorbar(cs, ax=axs, fraction=0.015, pad=0.02); cb.set_label('T (hot wall 1, cold wall 0)')
    save(fig, 'l3p02-fields.svg')


def nu_fig(R):
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    marks = {'Ra1e4': 'o', 'Ra1e5': 's', 'Ra1e6': '^'}
    for ra, col in zip(('Ra1e4', 'Ra1e5', 'Ra1e6'), (BLUE, ORANGE, NAVY)):
        ns = [n for n in MESHES if (ra, n) in R]
        err = [100 * (R[(ra, n)]['nu_hot'] / REF[ra]['hortmann'] - 1) for n in ns]
        ax.plot([1 / n for n in ns], err, marker=marks[ra], color=col, lw=2, ms=8, label=f'Ra = 10$^{ra[-1]}$')
    ax.axhspan(-2, 2, color='#e8eef5', zorder=0, label='±2 % band (Ra 10$^4$, 10$^5$)')
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xscale('log'); ax.set_xticks([1 / 160, 1 / 80, 1 / 40]); ax.set_xticklabels(['1/160', '1/80', '1/40']); ax.minorticks_off()
    ax.set_xlabel('cell size h / L'); ax.set_ylabel('Nu error vs. extrapolated reference (%)')
    ax.legend(frameon=False, fontsize=9)
    save(fig, 'l3p02-nu-mesh.svg')


def profile_fig(R, ra='Ra1e5'):
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6))
    for n in MESHES:
        if (ra, n) not in R:
            continue
        r = R[(ra, n)]
        a.plot(r['v'][:, 2], r['v'][:, 0], color=MESH[n], lw=2, label=f'{n}×{n}')
        b.plot(r['h'][:, 0], r['h'][:, 3], color=MESH[n], lw=2, label=f'{n}×{n}')
    a.set_xlabel('u (α/L) on x = 0.5'); a.set_ylabel('y / L'); a.axvline(0, color=INK, lw=0.6)
    b.set_xlabel('x / L'); b.set_ylabel('v (α/L) on y = 0.5'); b.axhline(0, color=INK, lw=0.6)
    a.legend(frameon=False, fontsize=9, title=f'Ra = 10$^{ra[-1]}$', title_fontsize=9)
    save(fig, 'l3p02-profiles.svg')


def schematic():
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, ec=INK, lw=1.5))
    ax.add_patch(plt.Rectangle((-0.04, 0), 0.04, 1, color='#c0392b')); ax.add_patch(plt.Rectangle((1, 0), 0.04, 1, color=BLUE))
    ax.text(-0.08, 0.5, 'T$_h$', ha='right', va='center', fontsize=12); ax.text(1.08, 0.5, 'T$_c$', ha='left', va='center', fontsize=12)
    ax.text(0.5, 1.03, 'adiabatic, no slip', ha='center', fontsize=9); ax.text(0.5, -0.07, 'adiabatic, no slip', ha='center', fontsize=9)
    ax.annotate('', xy=(0.5, 0.55), xytext=(0.5, 0.8), arrowprops=dict(arrowstyle='->', color=INK)); ax.text(0.53, 0.66, 'g', fontsize=12)
    ax.annotate('', xy=(0, -0.16), xytext=(1, -0.16), arrowprops=dict(arrowstyle='<->', color=INK)); ax.text(0.5, -0.22, 'L', ha='center', va='top')
    ax.text(0.5, 0.3, 'Pr = 0.71\nRa = gβΔT L³/(να)', ha='center', fontsize=9)
    ax.set_xlim(-0.3, 1.3); ax.set_ylim(-0.32, 1.12); ax.set_aspect('equal'); ax.axis('off')
    save(fig, 'l3p02-schematic.svg')


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    if TAG == 'esi-v2412':
        collect()
    R = {}
    for ra in RAS:
        for n in MESHES:
            if os.path.isdir(os.path.join(RUN, f'{ra}_{n}')):
                R[(ra, n)] = load(ra, n)
    for (ra, n), r in sorted(R.items()):
        print(ra, n, f"Nu {r['nu_hot']:.5f} umax {r['umax']:.4f}@{r['y_umax']:.4f} vmax {r['vmax']:.4f}@{r['x_vmax']:.4f} it {r['iterations']}")
    tables(R)
    finest = max(n for (_, n) in R if all((ra, n) in R for ra in RAS))
    fields_fig(R, finest); nu_fig(R); profile_fig(R); schematic()
