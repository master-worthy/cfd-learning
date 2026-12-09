#!/usr/bin/env python3
"""L5-P04: fluidised-bed runs against the exact steady bed of the two-fluid model (tools/l5p04_exact.py).
Reads cases/L5-P04/runs/<tag>/N<N>/<t>/alpha.particles.gz and p_inlet.dat / p_outlet.dat.
Usage (repository root): python tools/plot_l5p04.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci
import l5p04_exact as ex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L5/P04-fluidised-bed')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L5-P04/runs', TAG)
SAVE = dict(format='svg', bbox_inches='tight', metadata={'Date': None})
Hc = 0.6
DP_MOM = ex.rho_c * ex.U0**2 * (1 - 1 / ex.alpha_c)      # liquid momentum-flux change, inlet (in the bed) to outlet (clear)
DP_EXACT = ex.dp_bed + DP_MOM                             # p_in - p_out - rho_c g Hc in the steady state


def alpha(N, t):
    s = gzip.open(os.path.join(RUN, f'N{N}', t, 'alpha.particles.gz'), 'rt').read()
    m = re.search(r'internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(', s)
    n = int(m.group(1)); return np.array(s[m.end():].split(None, n)[:n], float)


def series(path):
    a = np.array([[float(v) for v in l.split()] for l in open(path) if not l.startswith('#')])
    return a[:, 0], a[:, 1]


def height(a, z, ad):
    """Bed surface: where alpha_d falls to half the bed value (linear interpolation from the top down)."""
    half = 0.5 * ad
    i = np.where(a > half)[0].max()
    return z[i] + (a[i] - half) / (a[i] - a[i + 1]) * (z[i + 1] - z[i])


def load(N):
    nz = 60 * N; dz = Hc / nz; z = (np.arange(nz) + 0.5) * dz
    times = sorted((t for t in os.listdir(os.path.join(RUN, f'N{N}')) if re.fullmatch(r'[0-9.]+', t)), key=float)
    A = {t: alpha(N, t) for t in times}
    fin = A[times[-1]]
    mid = (z > 0.1) & (z < 0.25)
    ad = fin[mid].mean()
    H = {float(t): height(a, z, ad) for t, a in A.items()}
    t1, pin = series(os.path.join(RUN, f'N{N}', 'p_inlet.dat')); t2, pout = series(os.path.join(RUN, f'N{N}', 'p_outlet.dat'))
    n = min(len(pin), len(pout)); dp = pin[:n] - pout[:n] - ex.rho_c * ex.g * Hc; tp = t1[:n]
    late = tp > tp[-1] - 5
    Hf = H[float(times[-1])]
    t99 = min(t for t, h in sorted(H.items()) if abs(h - Hf) <= 0.01 * (Hf - 0.2))
    tt = np.array(sorted(t for t in H if 1.0 <= t <= 4.0)); vp = np.polyfit(tt, [H[t] for t in tt], 1)[0]
    return dict(vp=vp, N=N, cells=nz, z=z, fin=fin, ad=ad, ad_spread=fin[mid].max() - fin[mid].min(), H=Hf, Ht=H, dp=dp[late].mean(),
                dp_t=tp, dp_s=dp, solids=fin.sum() * dz, t99=t99, ad_in=fin[0])


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    Ns = sorted(int(d[1:]) for d in os.listdir(RUN) if d.startswith('N'))
    R = {N: load(N) for N in Ns}
    with open(os.path.join(DATA, 'exact_values.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        for row in (('Superficial Reynolds number U0 d rho/mu', f'{ex.Re0:.1f}', '–'),
                    ('Wen-Yu factor 24 (1 + 0.15 Re^0.687)', f'{ex.CdsRes:.4f}', '–'),
                    ('Liquid fraction in the bed alpha_c', f'{ex.alpha_c:.6f}', '–'),
                    ('Solid fraction in the bed alpha_d', f'{ex.alpha_d:.6f}', '–'),
                    ('Bed height V_s / (A alpha_d)', f'{ex.H_bed:.4f}', 'm'),
                    ('Bed pressure drop (rho_d - rho_c) g V_s / A', f'{ex.dp_bed:.2f}', 'Pa'),
                    ('Liquid momentum-flux term rho U0^2 (1 - 1/alpha_c)', f'{DP_MOM:.3f}', 'Pa'),
                    ('p_in - p_out - rho_c g H_column in steady state', f'{DP_EXACT:.2f}', 'Pa'),
                    ('Single-particle terminal velocity (same drag law)', f'{ex.U_t:.4f}', 'm/s'),
                    ('Start-up: speed of the lifted packed layer U0 - U_p0', f'{ex.V_plug:.5f}', 'm/s'),
                    ('Start-up: time to full expansion', f'{ex.t_end:.3f}', 's')):
            w.writerow(row)
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# twoPhaseEulerFoam (OpenFOAM ESI v2412), Wen-Yu drag, 1D column; alpha_d = mean solid fraction for 0.1 < y < 0.25 m at the end of the run (30 s; N4 15 s); spread = max - min there; bed height where alpha_d falls to half the bed value; dp = p_in - p_out - rho_c g (0.6 m) averaged over the last 5 s; rise speed = slope of the bed height for 1 < t < 4 s; t99 = first written time (every 0.5 s) within 1 % of the final expansion\n')
        w = csv.writer(fh)
        w.writerow(('run', 'cells', 'alpha_d', 'alpha_d_err_pct', 'spread', 'alpha_d_inlet_cell', 'dp_bed', 'dp_err_pct', 'H_bed', 'H_err_pct', 'rise_speed', 't99_s', 'solid_volume'))
        w.writerow(('exact', '', f'{ex.alpha_d:.6f}', '0', '0', f'{ex.alpha_d:.6f}', f'{DP_EXACT:.2f}', '0', f'{ex.H_bed:.4f}', '0', f'{ex.V_plug:.5f}', f'{ex.t_end:.2f}', f'{ex.Vs:.4f}'))
        for N in Ns:
            r = R[N]
            w.writerow((f'N{N}', r['cells'], f"{r['ad']:.6f}", f"{100 * (r['ad'] / ex.alpha_d - 1):.3f}", f"{r['ad_spread']:.5f}", f"{r['ad_in']:.5f}",
                        f"{r['dp']:.2f}", f"{100 * (r['dp'] / DP_EXACT - 1):.3f}", f"{r['H']:.4f}", f"{100 * (r['H'] / ex.H_bed - 1):.2f}",
                        f"{r['vp']:.5f}", f"{r['t99']:.1f}", f"{r['solids']:.6f}"))
    if len(Ns) >= 3:
        f = [R[N] for N in Ns[::-1]]
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write(f'# Celik et al. (2008) GCI on N{Ns[-3]}, N{Ns[-2]}, N{Ns[-1]}, r = 2\n')
            w = csv.writer(fh); w.writerow(('quantity', 'finest', 'extrapolated', 'observed_order', 'GCI_fine_pct', 'exact'))
            for k, e in (('ad', ex.alpha_d), ('H', ex.H_bed)):
                g = gci(f[0][k], f[1][k], f[2][k])
                w.writerow(({'ad': 'alpha_d', 'H': 'H_bed'}[k], f'{f[0][k]:.6f}', f"{g['fext']:.6f}", f"{g['p']:.2f}", f"{100 * g['gci']:.3f}", f'{e:.6f}'))
                print(k, {a: (round(float(b), 6) if not isinstance(b, (bool, np.bool_)) else b) for a, b in g.items()})
    for N in Ns:
        r = R[N]; print(N, round(r['ad'], 6), round(100 * (r['ad'] / ex.alpha_d - 1), 3), round(r['dp'], 2), round(r['H'], 4), r['t99'], round(r['solids'], 6))
    cols = {1: '#9ec3e6', 2: '#4f8fcf', 4: '#0f2f57'}
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for N in Ns:
        ax.plot(R[N]['fin'], R[N]['z'], color=cols.get(N, BLUE), lw=1.5, label=f'N = {N} ({R[N]["cells"]} cells)')
    ax.plot([ex.alpha_d, ex.alpha_d, 0, 0], [0, ex.H_bed, ex.H_bed, Hc], color=ORANGE, lw=2, ls='--', label='exact steady bed')
    ax.set_xlabel('solid volume fraction α$_d$'); ax.set_ylabel('height y (m)'); ax.set_xlim(0, 0.45); ax.set_ylim(0, Hc)
    ax.legend(frameon=False, fontsize=8, loc='upper right')
    fig.savefig(os.path.join(FIG, 'l5p04-profile.svg'), **SAVE); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for N in Ns:
        tt = sorted(R[N]['Ht']); ax.plot(tt, [R[N]['Ht'][t] for t in tt], color=cols.get(N, BLUE), lw=1.5, marker='o', ms=3, label=f'N = {N}')
    te = np.array([0, ex.t_end, 15]); ax.plot(te, [ex.H0, ex.H_bed, ex.H_bed], color=ORANGE, lw=2, ls='--', label='exact (lifted plug, then steady bed)')
    ax.set_xlabel('time (s)'); ax.set_ylabel('bed height (m)'); ax.set_xlim(0, 15)
    ax.legend(frameon=False, fontsize=8, loc='lower right')
    fig.savefig(os.path.join(FIG, 'l5p04-height.svg'), **SAVE); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for N in Ns:
        ax.plot(R[N]['dp_t'], R[N]['dp_s'], color=cols.get(N, BLUE), lw=1.2, label=f'N = {N}')
    ax.axhline(DP_EXACT, color=ORANGE, lw=2, ls='--', label=f'exact {DP_EXACT:.1f} Pa')
    ax.set_xlabel('time (s)'); ax.set_ylabel('p$_{in}$ − p$_{out}$ − ρ$_c$ g H$_{column}$ (Pa)'); ax.set_xlim(0, 15)
    ax.legend(frameon=False, fontsize=8, loc='lower right')
    fig.savefig(os.path.join(FIG, 'l5p04-dp.svg'), **SAVE); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
