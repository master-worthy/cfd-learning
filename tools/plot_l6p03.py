#!/usr/bin/env python3
"""L6-P03: laminar plane jet runs against the exact Bickley solution with two scalars (tools/l6p03_exact.py).
Reads cases/L6-P03/runs/<tag>/N<N>/{U,s1,s2,C}.gz.
Usage (repository root): python tools/plot_l6p03.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci
import l6p03_exact as ex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L6/P03-jet-mixing')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L6-P03/runs', TAG)
SAVE = dict(format='svg', bbox_inches='tight', metadata={'Date': None})
XG = 60.0


def rd(path, vec=False):
    s = gzip.open(path, 'rt').read()
    m = re.search(r'internalField\s+nonuniform\s+List<(scalar|vector)>\s*(\d+)\s*\(', s)
    n = int(m.group(2)); body = s[m.end():]
    if vec:
        return np.array([[float(t) for t in q.split()] for q in re.findall(r'\(([^()]+)\)', body[:body.index('\n)')])[:n]])
    return np.array(body.split(None, n)[:n], float)


def axis_value(y, f):
    """Symmetric extrapolation to y = 0 from the first two cell centres (f = f0 + a y^2)."""
    return f[0] + (f[0] - f[1]) * y[0]**2 / (y[1]**2 - y[0]**2)


def half(y, f, f0):
    i = np.where(f < 0.5 * f0)[0][0]
    return y[i - 1] + (f[i - 1] - 0.5 * f0) / (f[i - 1] - f[i]) * (y[i] - y[i - 1])


def load(N):
    d = os.path.join(RUN, f'N{N}')
    C = rd(os.path.join(d, 'C.gz'), True); U = rd(os.path.join(d, 'U.gz'), True)
    S = {1: rd(os.path.join(d, 's1.gz')), 2: rd(os.path.join(d, 's2.gz'))}
    nx, ny = 120 * N, 40 * N
    X = C[:, 0].reshape(ny, nx); Y = C[:, 1].reshape(ny, nx)
    u = U[:, 0].reshape(ny, nx); s = {k: v.reshape(ny, nx) for k, v in S.items()}
    x, y = X[0], Y[:, 0]
    out = dict(N=N, cells=nx * ny, x=x, y=y, u=u, s=s, uc=np.array([axis_value(y, u[:, i]) for i in range(nx)]),
               cc={k: np.array([axis_value(y, s[k][:, i]) for i in range(nx)]) for k in s})
    out['hu'] = np.array([half(y, u[:, i], out['uc'][i]) for i in range(nx)])
    out['hc'] = {k: np.array([half(y, s[k][:, i], out['cc'][k][i]) for i in range(nx)]) for k in s}
    at = lambda f: np.interp(XG, x, f)
    out.update(uc60=at(out['uc']), c160=at(out['cc'][1]), c260=at(out['cc'][2]), hu60=at(out['hu']), hc260=at(out['hc'][2]))
    out['it'] = open(os.path.join(d, 'iterations.txt')).read().strip()
    return out


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    Ns = sorted(int(d[1:]) for d in os.listdir(RUN) if d.startswith('N'))
    R = {N: load(N) for N in Ns}
    E = dict(uc60=ex.u_c(XG), c160=ex.c_c(XG, 1), c260=ex.c_c(XG, 2), hu60=ex.half_u(XG), hc260=ex.half_c(XG, 2))
    with open(os.path.join(DATA, 'exact_values.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        for row in (('Momentum flux K and scalar flux Q (per unit depth)', '1', 'm³/s² and m²/s'),
                    ('Similarity variable eta = B y / x^(2/3); B', f'{ex.B:.6f}', 'm^-1/3'),
                    ('Centreline velocity at x = 60', f"{E['uc60']:.6f}", 'm/s'),
                    ('Centreline scalar at x = 60 (Sc = 1)', f"{E['c160']:.6f}", '–'),
                    ('Centreline scalar at x = 60 (Sc = 2)', f"{E['c260']:.6f}", '–'),
                    ('Velocity half-width at x = 60', f"{E['hu60']:.5f}", 'm'),
                    ('Scalar half-width at x = 60 (Sc = 2)', f"{E['hc260']:.5f}", 'm'),
                    ('Ratio of centreline scalars Sc 2 / Sc 1 = I(4)/I(6)', f'{ex.I(4) / ex.I(6):.6f}', '–')):
            w.writerow(row)
    with open(os.path.join(DATA, 'inlet_profiles.csv'), 'w', newline='') as fh:
        fh.write('# exact Bickley-jet inlet profiles at x = 10 (K = Q = 1; nu = 0.01); y in m; use as a profile for the inlet boundary\n')
        w = csv.writer(fh); w.writerow(('y', 'u', 'v', 'c_Sc1', 'c_Sc2'))
        for yy in np.round(np.arange(0, 20.0001, 0.02), 4):
            w.writerow((f'{yy:g}', f'{ex.u(ex.X_IN, yy):.8e}', f'{ex.v(ex.X_IN, yy):.8e}', f'{ex.c(ex.X_IN, yy, 1):.8e}', f'{ex.c(ex.X_IN, yy, 2):.8e}'))
    keys = ('uc60', 'c160', 'c260', 'hu60', 'hc260')
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# simpleFoam + scalarTransport (OpenFOAM ESI v2412); values at x = 60 interpolated between cell columns; centreline values extrapolated to y = 0 (symmetric quadratic); errors relative to the exact solution\n')
        w = csv.writer(fh)
        w.writerow(('run', 'cells', 'iterations', 'u_c', 'err_pct', 'c_Sc1', 'err_pct', 'c_Sc2', 'err_pct', 'half_u', 'err_pct', 'half_c_Sc2', 'err_pct', 'max_axis_err_pct'))
        w.writerow(('exact', '', '') + tuple(v for k in keys for v in (f'{E[k]:.6f}', '0')) + ('0',))
        for N in Ns:
            r = R[N]
            m = r['x'] <= 65
            mx = 100 * max(np.max(np.abs(r['uc'][m] / np.array([ex.u_c(t) for t in r['x'][m]]) - 1)),
                           np.max(np.abs(r['cc'][2][m] / np.array([ex.c_c(t, 2) for t in r['x'][m]]) - 1)))
            w.writerow((f'N{N}', r['cells'], r['it']) + tuple(v for k in keys for v in (f'{r[k]:.6f}', f'{100 * (r[k] / E[k] - 1):.3f}')) + (f'{mx:.3f}',))
    if len(Ns) >= 3:
        f = [R[N] for N in Ns[::-1]]
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write(f'# Celik et al. (2008) GCI on N{Ns[-3]}, N{Ns[-2]}, N{Ns[-1]}, r = 2\n')
            w = csv.writer(fh); w.writerow(('quantity', 'finest', 'extrapolated', 'observed_order', 'GCI_fine_pct', 'exact'))
            for k in ('uc60', 'c260'):
                g = gci(f[0][k], f[1][k], f[2][k])
                w.writerow((k, f'{f[0][k]:.6f}', f"{g['fext']:.6f}", f"{g['p']:.2f}", f"{100 * g['gci']:.4f}", f'{E[k]:.6f}'))
                print(k, {a: (round(float(b), 6) if not isinstance(b, (bool, np.bool_)) else b) for a, b in g.items()})
    for N in Ns:
        print(N, R[N]['it'], [round(100 * (R[N][k] / E[k] - 1), 3) for k in keys])
    r = R[Ns[-1]]; xs = np.linspace(ex.X_IN, ex.X_OUT, 200)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(xs, [ex.u_c(t)**-3 for t in xs], color=ORANGE, lw=2.4, label='exact')
    ax.plot(xs, [ex.c_c(t, 2)**-3 for t in xs], color=ORANGE, lw=2.4)
    ax.plot(r['x'][::4], r['uc'][::4]**-3, 'o', color=NAVY, ms=3.5, label='velocity, u$_c^{-3}$')
    ax.plot(r['x'][::4], r['cc'][1][::4]**-3, 's', color=BLUE, ms=3, mfc='none', label='scalar Sc = 1, c$_c^{-3}$')
    ax.plot(r['x'][::4], r['cc'][2][::4]**-3, '^', color=INK, ms=3.5, label='scalar Sc = 2, c$_c^{-3}$')
    ax.set_xlabel('x from the virtual origin'); ax.set_ylabel('centreline value$^{-3}$'); ax.set_xlim(ex.X_IN, ex.X_OUT)
    ax.legend(frameon=False, fontsize=8, loc='upper left')
    fig.savefig(os.path.join(FIG, 'l6p03-centreline.svg'), **SAVE); plt.close(fig)
    i = np.argmin(np.abs(r['x'] - XG)); xx = r['x'][i]; eta = ex.B * r['y'] / xx**(2 / 3)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    et = np.linspace(0, 3, 200)
    ax.plot(et, 1 / np.cosh(et)**2, color=ORANGE, lw=2.4, label='exact: sech²η (u, and scalar Sc = 1)')
    ax.plot(et, 1 / np.cosh(et)**4, color=ORANGE, lw=2.4, ls='--', label='exact: sech⁴η (scalar Sc = 2)')
    ax.plot(eta, r['u'][:, i] / ex.u_c(xx), 'o', color=NAVY, ms=3, label='u / u$_c$')
    ax.plot(eta, r['s'][1][:, i] / ex.c_c(xx, 1), 's', color=BLUE, ms=3, mfc='none', label='c / c$_c$, Sc = 1')
    ax.plot(eta, r['s'][2][:, i] / ex.c_c(xx, 2), '^', color=INK, ms=3, label='c / c$_c$, Sc = 2')
    ax.set_xlim(0, 3); ax.set_ylim(0, 1.05); ax.set_xlabel('η = B y / x$^{2/3}$'); ax.set_ylabel('profile / exact centreline value')
    ax.legend(frameon=False, fontsize=8, loc='upper right')
    fig.savefig(os.path.join(FIG, 'l6p03-profiles.svg'), **SAVE); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
