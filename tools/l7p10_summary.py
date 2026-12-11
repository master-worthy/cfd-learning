#!/usr/bin/env python3
"""L7-P10: summarise the overset runs (still, move) against the DFG 2D-1 benchmark; write page data and figures.
Benchmark (FEATFLOW page, opened 2026-12-10): C_D = 5.57953523384, C_L = 0.010618948146, dp = 0.11752016697.
Cell types at t = 1 s: cases/L7-P10/runs/esi-v2412/<run>/celltypes_t1.csv (x, y, type) and overset_counts.csv (from the log).
Usage (repository root): python3 tools/l7p10_summary.py
"""
import os, re
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P10-overset')
RUN = os.path.join(ROOT, 'cases/L7-P10/runs/esi-v2412')
CD, CL, DP, TE = 5.57953523384, 0.010618948146, 0.11752016697, 8.0
num = lambda s: [float(x) for x in re.findall(r'[-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?', s)]
def series(p): return np.array([num(l) for l in open(p) if l.strip() and not l[0].isalpha() and not l.startswith('#')])
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
rows = ['run,set-up,Cd,Cd_err_pct,Cl,Cl_err_pct,dp,dp_err_pct,holes_t1,interpolated_t1,missing-donor warnings in log']
res = {}
for n, desc in (('still', 'component 96 × 6 · no motion'), ('move', 'component 96 × 6 · moved 0.1 m and back'),
                ('stillFine', 'component 192 × 12 graded · no motion'), ('moveFine', 'component 192 × 12 graded · moved 0.1 m and back')):
    b = os.path.join(RUN, n)
    if not os.path.isdir(b): continue
    c = series(b + '/coeffs.dat'); pr = series(b + '/probes_p.dat')
    hd = [l for l in open(b + '/coeffs.dat') if l.startswith('# Time')][0].split()[1:]
    icd, icl = hd.index('Cd'), hd.index('Cl')
    i = min(np.searchsorted(c[:, 0], TE - 1e-9), len(c) - 1); j = min(np.searchsorted(pr[:, 0], TE - 1e-9), len(pr) - 1)
    cd, cl, dp = c[i, icd], c[i, icl], pr[j, 1] - pr[j, 2]; res[n] = cd
    oc = series(b + '/overset_counts.csv'); k = np.argmin(abs(oc[:, 0] - 1.0))
    rows.append(f'{n},{desc},{cd:.4f},{100*(cd-CD)/CD:.3f},{cl:.5f},{100*(cl-CL)/CL:.1f},{dp:.5f},{100*(dp-DP)/DP:.2f},{int(oc[k,3])},{int(oc[k,2])},none')
open(PAGE + '/data/runs_esi-v2412.csv', 'w').write('\n'.join(rows) + '\n'); print('\n'.join(rows))
for a, b in (('move', 'still'), ('moveFine', 'stillFine')):
    if a in res and b in res: print(f'{a} vs {b}: {100*(res[a]-res[b])/res[b]:.4f} %')
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(2, 1, figsize=(6.4, 5.4), sharex=True)
for n, lab in (('still', 'no motion'), ('move', 'moved 0.1 m and back'), ('moveFine', 'moved, fine component')):
    b = os.path.join(RUN, n)
    if os.path.isdir(b):
        c = series(b + '/coeffs.dat'); hd = [l for l in open(b + '/coeffs.dat') if l.startswith('# Time')][0].split()[1:]
        ax[0].plot(c[:, 0], c[:, hd.index('Cd')], lw=1, label=lab); ax[1].plot(c[:, 0], c[:, hd.index('Cl')], lw=1, label=lab)
ax[0].axhline(CD, color='k', ls='--', lw=.8, label='DFG 2D-1'); ax[1].axhline(CL, color='k', ls='--', lw=.8)
ax[0].set_ylabel('C_D'); ax[1].set_ylabel('C_L'); ax[1].set_xlabel('t  [s]'); ax[0].legend(frameon=False, fontsize=8)
ax[0].set_ylim(0, 20); ax[1].set_ylim(-3, 3)
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p10-coeffs.svg'); plt.close(fig)
p = os.path.join(RUN, 'move/celltypes_t1.csv')
if os.path.exists(p):
    d = np.loadtxt(p, delimiter=',', skiprows=1)
    d = d[(d[:, 0] > 0.08) & (d[:, 0] < 0.32) & (d[:, 1] > 0.19)]   # only the window plotted (keeps the SVG small)
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    for t, col, lab in ((0, '#c8c8c8', 'calculated'), (1, '#d62728', 'interpolated (fringe)'), (2, '#1f3a93', 'hole')):
        m = d[:, 2] == t; ax.scatter(d[m, 0], d[m, 1], s=3 if t else 1, c=col, label=lab, lw=0)
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(0.2 + 0.05 * np.cos(th), 0.3 + 0.05 * np.sin(th), 'k', lw=.8); ax.plot(0.2 + 0.09 * np.cos(th), 0.3 + 0.09 * np.sin(th), 'k--', lw=.6)
    ax.axhline(0.41, color='k', lw=1.2); ax.set_xlim(0.08, 0.32); ax.set_ylim(0.19, 0.42); ax.set_aspect('equal')
    ax.set_xlabel('x  [m]'); ax.set_ylabel('y  [m]'); ax.legend(frameon=False, fontsize=7, loc='lower right', markerscale=3)
    fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p10-celltypes.svg'); plt.close(fig)
