#!/usr/bin/env python3
"""L3-P03: counterflow exchanger runs against the exact fully developed relations (tools/l3p03_exact.py).
Reads cases/L3-P03/runs/<tag>/N<N>/<iter>/<region>/T.gz (last and half iteration count), writes data CSVs and figures.
Usage (repository root): python tools/plot_l3p03.py [esi-v2412]
"""
import csv, gzip, os, shutil, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci
import l3p03_exact as ex
import l3p03_read as rd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L3/P03-counterflow-exchanger')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L3-P03/runs', TAG)
SAVE = dict(format='svg', bbox_inches='tight', metadata={'Date': None})


def load(N, it):
    d = tempfile.mkdtemp()
    try:
        for r in ('fluidA', 'fluidB', 'solid'):
            os.makedirs(os.path.join(d, str(it), r))
            with open(os.path.join(d, str(it), r, 'T'), 'wb') as fh:
                fh.write(gzip.open(os.path.join(RUN, f'N{N}', str(it), r, 'T.gz')).read())
        return rd.analyse(d, N, str(it))
    finally:
        shutil.rmtree(d)


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    Ns = sorted(int(d[1:]) for d in os.listdir(RUN) if d.startswith('N'))
    R, conv = {}, {}
    for N in Ns:
        R[N] = load(N, 1000 * N)
        half = load(N, 500 * N)
        conv[N] = max(abs(half['U_mid'] / R[N]['U_mid'] - 1), abs(half['eps'] / R[N]['eps'] - 1))
    with open(os.path.join(DATA, 'exact_values.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        for row in (('Fluid resistance per channel H/(3k)', f'{ex.R_fluid:.6e}', 'm² K/W'),
                    ('Wall resistance t/k_w', f'{ex.t / ex.kw:.6e}', 'm² K/W'),
                    ('Overall coefficient U', f'{ex.U:.4f}', 'W/(m² K)'),
                    ('Interface temperature ratio theta', f'{ex.theta:.6f}', '–'),
                    ('Capacity rate per channel C = rho cp u H', f'{ex.C:.1f}', 'W/(m K) per metre of depth'),
                    ('NTU = U L / C', f'{ex.NTU:.6f}', '–'),
                    ('Ideal effectiveness NTU/(1 + NTU)', f'{ex.eps:.6f}', '–')):
            w.writerow(row)
    f = [R[N] for N in Ns[::-1]]
    g = {k: gci(f[0][k], f[1][k], f[2][k]) for k in ('U_mid', 'eps')} if len(Ns) >= 3 else {}
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# chtMultiRegionSimpleFoam (OpenFOAM ESI v2412), frozen plug flow; middle values at x = 0.5 m; U = q / (T_bA - T_bB); theta = (T_iA - T_bB) / (T_bA - T_bB); change = largest relative change between half and full iteration count\n')
        w = csv.writer(fh)
        w.writerow(('run', 'cells', 'U_mid', 'U_err_pct', 'theta_mid', 'theta_err_pct', 'q_mid', 'Tout_A', 'Tout_B', 'eps', 'eps_vs_ideal_pct', 'iter_change'))
        w.writerow(('exact or ideal', '', f'{ex.U:.4f}', '0', f'{ex.theta:.6f}', '0', '', '', '', f'{ex.eps:.6f}', '0', ''))
        for N in Ns:
            r = R[N]
            w.writerow((f'N{N}', r['cells'], f"{r['U_mid']:.4f}", f"{100 * (r['U_mid'] / ex.U - 1):.3f}", f"{r['theta_mid']:.6f}",
                        f"{100 * (r['theta_mid'] / ex.theta - 1):.4f}", f"{r['q_mid']:.2f}", f"{r['ToutA']:.4f}", f"{r['ToutB']:.4f}",
                        f"{r['eps']:.6f}", f"{100 * (r['eps'] / ex.eps - 1):.2f}", f'{conv[N]:.1e}'))
    if g:
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write(f'# Celik et al. (2008) GCI on the three finest meshes (N{Ns[-3]}, N{Ns[-2]}, N{Ns[-1]}), r = 2\n')
            w = csv.writer(fh); w.writerow(('quantity', 'finest', 'extrapolated', 'observed_order', 'GCI_fine_pct', 'exact_or_ideal'))
            w.writerow(('U_mid', f"{f[0]['U_mid']:.4f}", f"{g['U_mid']['fext']:.4f}", f"{g['U_mid']['p']:.2f}", f"{100 * g['U_mid']['gci']:.3f}", f'{ex.U:.4f}'))
            w.writerow(('eps', f"{f[0]['eps']:.6f}", f"{g['eps']['fext']:.6f}", f"{g['eps']['p']:.2f}", f"{100 * g['eps']['gci']:.3f}", f'{ex.eps:.6f}'))
    for N in Ns:
        r = R[N]; print(N, r['cells'], round(r['U_mid'], 4), round(100 * (r['U_mid'] / ex.U - 1), 3), round(r['theta_mid'], 6), round(r['eps'], 6), conv[N])
    for k, v in g.items(): print(k, {a: (round(b, 6) if isinstance(b, float) else b) for a, b in v.items()})

    P = R[Ns[-1]]['profiles']; x = P['x']
    # Fig 1: bulk temperatures along the exchanger
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(x, P['TbA'], color=ORANGE, lw=2, label='hot stream A, bulk')
    ax.plot(x, P['TbB'], color=NAVY, lw=2, label='cold stream B, bulk')
    ax.plot(x, P['TiA'], color=INK, lw=1, ls='--', label='wall surface, A side')
    ax.set_xlabel('x (m)'); ax.set_ylabel('temperature (K)'); ax.set_xlim(0, 1)
    ax.legend(frameon=False, fontsize=8, loc='upper right')
    fig.savefig(os.path.join(FIG, 'l3p03-bulk.svg'), **SAVE); plt.close(fig)
    # Fig 2: local U along the exchanger, all meshes
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    cols = {1: '#9ec3e6', 2: '#4f8fcf', 4: '#2166ac', 8: '#0f2f57'}
    for N in Ns:
        Q = R[N]['profiles']; ax.plot(Q['x'], Q['U'], color=cols.get(N, BLUE), lw=1.4, label=f'N = {N} ({R[N]["cells"]} cells)')
    ax.axhline(ex.U, color=ORANGE, lw=2, ls='--', label=f'exact, fully developed: {ex.U:.2f}')
    ax.set_ylim(0, 260); ax.set_xlim(0, 1)
    ax.set_xlabel('x (m)'); ax.set_ylabel('local U = q / (T$_{bA}$ − T$_{bB}$)  (W/(m² K))')
    ax.legend(frameon=False, fontsize=8, loc='upper center')
    fig.savefig(os.path.join(FIG, 'l3p03-local-U.svg'), **SAVE); plt.close(fig)
    # Fig 3: temperature profile across the three layers at x = 0.5
    nx = len(x); j = nx // 2
    N = Ns[-1]; nf, ns = 10 * N, 4 * N
    yA = (np.arange(nf) + 0.5) * ex.H / nf
    yS = ex.H + (np.arange(ns) + 0.5) * ex.t / ns
    yB = ex.H + ex.t + (np.arange(nf) + 0.5) * ex.H / nf
    Tm = lambda a: 0.5 * (a[:, j - 1] + a[:, j])
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.axvspan(ex.H * 1000, (ex.H + ex.t) * 1000, color='#d9d9d9', lw=0)
    ax.plot(yA * 1000, Tm(P['TA']), color=ORANGE, lw=2, label='stream A')
    ax.plot(yS * 1000, Tm(P['TS']), color=INK, lw=2, label='steel wall')
    ax.plot(yB * 1000, Tm(P['TB']), color=NAVY, lw=2, label='stream B')
    # exact fully developed shape for the same q and bulk temperatures: parabola in each stream, straight line in the wall
    qm, ta, tb = Tm(P['q'][None, :])[0], Tm(P['TbA'][None, :])[0], Tm(P['TbB'][None, :])[0]
    ya = np.linspace(0, ex.H, 50); yb = np.linspace(0, ex.H, 50)
    ax.plot(ya * 1000, ta + qm * ex.H / (6 * ex.k) - qm * ya**2 / (2 * ex.k * ex.H), color=INK, lw=1, ls=':', label='exact shape (same q and bulk T)')
    ax.plot((2 * ex.H + ex.t - yb) * 1000, tb - qm * ex.H / (6 * ex.k) + qm * yb**2 / (2 * ex.k * ex.H), color=INK, lw=1, ls=':')
    ax.plot([ex.H * 1000, (ex.H + ex.t) * 1000], [ta - qm * ex.H / (3 * ex.k), ta - qm * ex.H / (3 * ex.k) - qm * ex.t / ex.kw], color=INK, lw=1, ls=':')
    ax.set_xlabel('y (mm)'); ax.set_ylabel('temperature at x = 0.5 m (K)'); ax.set_xlim(0, (2 * ex.H + ex.t) * 1000)
    ax.legend(frameon=False, fontsize=8, loc='lower left')
    fig.savefig(os.path.join(FIG, 'l3p03-profile.svg'), **SAVE); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
