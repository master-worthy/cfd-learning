#!/usr/bin/env python3
"""L4-P01: cylinder in a channel at Re = 100 (DFG 2D-2), pimpleFoam runs against the FEATFLOW reference values.

For each run: concatenate the forceCoeffs histories (one folder per restart), take the last complete lift cycle
(from one minimum of Cl to the next) for min/max/mean/amp of Cd and Cl as defined on the benchmark page, and the shedding
frequency from the mean period of the last 10 cycles (St = f D / U_mean, D = 0.1, U_mean = 1). p_diff = p(0.15, 0.2) - p(0.25, 0.2).
Usage (repository root): python tools/plot_l4p01.py [esi-v2412 | foundation-v13]
"""
import csv, glob, gzip, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L4/P01-cylinder-re100')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L4-P01/runs', TAG)
# FEATFLOW DFG 2D-2 page, level 6, k = 1/200 (finest row of each table)
REF = dict(cd_max=3.2200, cd_min=3.1569, cd_mean=3.1884, cl_max=0.9859, cl_min=-1.0206, st=0.30188)
NS = (1, 2, 3, 4)
MESH = {1: '#9ec3e6', 2: '#4f8fcf', 3: '#0f2f57', 4: '#08172b'}


def history(d, sub, cols):
    rows = {}
    pat = f'{d}/postProcessing/{sub}/*/' + ('p' if sub == 'probes' else '*.dat')
    for f in sorted(glob.glob(pat), key=lambda p: float(p.split('/')[-2])):
        for l in open(f):
            if l.startswith('#') or not l.strip(): continue
            v = l.split(); rows[float(v[0])] = [float(v[c]) for c in cols]
    t = np.array(sorted(rows)); return t, np.array([rows[x] for x in t])


def collect():
    for n in NS:
        fnd = TAG.startswith('foundation')      # Foundation: runs/L4-P01-foundation, forceCoeffs columns Time Cm Cd Cl
        src = os.path.join(ROOT, f'runs/L4-P01-foundation/N{n}' if fnd else f'runs/L4-P01/N{n}')
        if not os.path.isdir(src): continue
        dst = os.path.join(RUN, f'N{n}'); os.makedirs(dst, exist_ok=True)
        t, c = history(src, 'coeffs', (2, 3) if fnd else (1, 4)); _, p = history(src, 'probes', (1, 2))
        k = min(len(t), len(p))
        with gzip.open(os.path.join(dst, 'history.csv.gz'), 'wt') as fh:
            fh.write('t,Cd,Cl,p_front,p_rear\n')
            for i in range(len(t)):
                pf, pr = (p[i] if i < len(p) else (np.nan, np.nan))
                fh.write(f'{t[i]:.8f},{c[i, 0]:.8e},{c[i, 1]:.8e},{pf:.8e},{pr:.8e}\n')
        with open(os.path.join(src, 'log.solver'), 'rb') as a, gzip.open(os.path.join(dst, 'log.solver.gz'), 'wb') as b:
            b.write(a.read()[-200000:])       # tail of the log only (the full log is large)
        for f in ('log.checkMesh',):
            if os.path.exists(os.path.join(src, f)): shutil.copy(os.path.join(src, f), dst)


def analyse(n):
    a = np.genfromtxt(gzip.open(os.path.join(RUN, f'N{n}', 'history.csv.gz'), 'rt'), delimiter=',', names=True)
    t, cd, cl, pd = a['t'], a['Cd'], a['Cl'], a['p_front'] - a['p_rear']
    m = t > t[-1] - 3.0
    tm, clm = t[m], cl[m]
    w = 0.1                                   # a lift minimum is the lowest value within +-0.1 s (period about 0.33 s)
    mins = [i for i in range(len(clm)) if tm[i] - w > tm[0] and tm[i] + w < tm[-1]
            and clm[i] == clm[(tm > tm[i] - w) & (tm < tm[i] + w)].min()]
    # refine minima times by a parabola through three points
    tmin = []
    for i in mins:
        y0, y1, y2 = clm[i - 1], clm[i], clm[i + 1]; x0, x1, x2 = tm[i - 1], tm[i], tm[i + 1]
        den = (x0 - x1) * (x0 - x2) * (x1 - x2); A = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / den
        B = (x2 * x2 * (y0 - y1) + x1 * x1 * (y2 - y0) + x0 * x0 * (y1 - y2)) / den
        tmin.append(-B / (2 * A))
    period = np.mean(np.diff(tmin[-11:]))
    c = (t >= tm[mins[-2]]) & (t <= tm[mins[-1]])
    r = dict(cd_max=cd[c].max(), cd_min=cd[c].min(), cl_max=cl[c].max(), cl_min=cl[c].min(), st=0.1 / period,
             pdiff_max=pd[c].max(), pdiff_min=pd[c].min(), t_end=t[-1], cycles=len(tmin))
    r['cd_mean'] = 0.5 * (r['cd_max'] + r['cd_min']); r['cd_amp'] = r['cd_max'] - r['cd_min']
    r['cl_mean'] = 0.5 * (r['cl_max'] + r['cl_min']); r['cl_amp'] = r['cl_max'] - r['cl_min']
    r['t'], r['cd'], r['cl'], r['t0'] = t, cd, cl, tm[mins[-2]]
    return r


def gci_r(f1, f2, f3, r21, r32, Fs=1.25):
    """Celik et al. 2008 with unequal refinement ratios (fixed-point iteration for p); f1 finest."""
    e21, e32 = f2 - f1, f3 - f2; sg = np.sign(e32 / e21); p = 2.0
    for _ in range(200):
        q = np.log((r21 ** p - sg) / (r32 ** p - sg)); p = abs(np.log(abs(e32 / e21)) + q) / np.log(r21)
    fext = (r21 ** p * f1 - f2) / (r21 ** p - 1)
    return dict(p=p, fext=fext, gci=Fs * abs((f1 - f2) / f1) / (r21 ** p - 1), osc=sg < 0)


def cells(n):
    f = os.path.join(RUN, f'N{n}', 'log.checkMesh')
    if os.path.exists(f):
        for l in open(f):
            if l.strip().startswith('cells:'): return int(l.split()[1])
    return ''


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    if TAG == 'esi-v2412' or TAG.startswith('foundation'): collect()
    R = {}
    for n in NS:
        if not os.path.exists(os.path.join(RUN, f'N{n}', 'history.csv.gz')): continue
        try: R[n] = analyse(n)
        except (IndexError, ValueError): print(f'N{n}: not enough cycles yet')
    keys = ('cd_max', 'cd_min', 'cd_mean', 'cl_max', 'cl_min', 'st')
    rows = [dict(run='FEATFLOW level 6', cells=133120, **{k: f'{REF[k]:.4f}' for k in keys}, cd_amp='0.0631', cl_amp='2.008', pdiff_max='', pdiff_min='', t_end='')]
    for n, r in R.items():
        rows.append(dict(run=f'N{n}', cells=cells(n), **{k: f'{r[k]:.4f}' for k in keys}, cd_amp=f"{r['cd_amp']:.4f}", cl_amp=f"{r['cl_amp']:.4f}",
                         pdiff_max=f"{r['pdiff_max']:.4f}", pdiff_min=f"{r['pdiff_min']:.4f}", t_end=f"{r['t_end']:.2f}"))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# pimpleFoam (OpenFOAM ESI v2412), last complete lift cycle; St from the mean period of the last 10 cycles. Reference row: FEATFLOW DFG 2D-2 page, level 6, k = 1/200 (cells = elements there)\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows: print(r_)
    if all(n in R for n in (1, 2, 3)):
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write('# Meshes N1 / N2 / N3 (cell size ratios 2 and 1.5); GCI after Celik et al. 2008 with unequal ratios; reference = FEATFLOW level 6\n')
            fh.write('quantity,reference,N1,N2,N3,observed_order,extrapolated,GCI_fine_percent\n')
            for k in ('cd_max', 'cd_mean', 'cl_max', 'st'):
                g = gci_r(R[3][k], R[2][k], R[1][k], 1.5, 2.0)
                fh.write(f"{k},{REF[k]:.4f},{R[1][k]:.4f},{R[2][k]:.4f},{R[3][k]:.4f},{g['p']:.2f},{g['fext']:.4f},{100 * g['gci']:.2f}\n")
                print(k, g)
    fig, (a, b) = plt.subplots(2, 1, figsize=(7, 5.2), sharex=True)
    for n, r in R.items():
        s = (r['t'] >= r['t0']) & (r['t'] <= r['t0'] + 0.34)
        a.plot(r['t'][s] - r['t0'], r['cd'][s], color=MESH[n], lw=1.8, label=f'N{n} ({cells(n)} cells)')
        b.plot(r['t'][s] - r['t0'], r['cl'][s], color=MESH[n], lw=1.8)
    for ax, lo, hi in ((a, REF['cd_min'], REF['cd_max']), (b, REF['cl_min'], REF['cl_max'])):
        ax.axhline(lo, color=ORANGE, lw=1, ls='--'); ax.axhline(hi, color=ORANGE, lw=1, ls='--')
    a.plot([], [], color=ORANGE, ls='--', lw=1, label='reference min and max')
    a.set_ylabel('C_D'); b.set_ylabel('C_L'); b.set_xlabel('t − t₀ (s), one shedding cycle'); a.legend(frameon=False, fontsize=8, ncol=4, loc='upper center', bbox_to_anchor=(0.5, 1.22))
    fig.savefig(os.path.join(FIG, 'l4p01-cycle.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    n = 2 if 2 in R else max(R); r = R[n]                  # N2 runs from rest; N3 starts from the N2 field at t = 10 s
    fig, ax = plt.subplots(figsize=(7, 2.8))
    ax.plot(r['t'], r['cl'], color=BLUE, lw=0.8); ax.set_xlabel('t (s)'); ax.set_ylabel('C_L'); ax.set_xlim(0, r['t'][-1]); ax.set_ylim(-1.5, 1.5)
    fig.savefig(os.path.join(FIG, 'l4p01-history.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
