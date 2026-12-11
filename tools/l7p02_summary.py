#!/usr/bin/env python3
"""L7-P02: summarise the moving-cylinder runs against the DFG 2D-1 benchmark and write the page data and figures.
Benchmark (FEATFLOW page, opened 2026-12-10): C_D = 5.57953523384, C_L = 0.010618948146, dp = 0.11752016697.
Usage (repository root): python3 tools/l7p02_summary.py
"""
import os, re
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P02-smoothing-methods')
CD, CL, DP = 5.57953523384, 0.010618948146, 0.11752016697
RUNS = [('static', 'no motion · 4 200 cells'), ('uniform', 'uniform diffusivity'), ('invDist', 'inverseDistance (cylinder)'),
        ('quadInvDist', 'quadratic inverseDistance (cylinder)'), ('sbr', 'displacementSBRStress'),
        ('uniformH2', 'uniform · move 0.1 m'), ('quadInvDistH2', 'quadratic inverseDistance · move 0.1 m'),
        ('staticN2', 'no motion · 16 800 cells'), ('uniformN2', 'uniform · 16 800 cells')]
num = lambda s: [float(x) for x in re.findall(r'[-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?', s)]
def series(p): return np.array([num(l) for l in open(p) if l.strip() and not l.startswith('#')])
def quality(p):
    if not os.path.exists(p): return float('nan'), float('nan'), 'missing'
    s = open(p).read(); no = re.search(r'non-orthogonality Max: ([0-9.e+-]+)', s); sk = re.search(r'Max skewness = ([0-9.e+-]+)', s)
    ok = 'FAILED' if ('***' in s or 'Failed' in s) else 'OK'
    return float(no.group(1)) if no else float('nan'), float(sk.group(1)) if sk else float('nan'), ok
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
for fl in ('esi-v2412', 'foundation-v13'):
    rows = ['run,set-up,Cd,Cd_err_pct,Cl,Cl_err_pct,dp,dp_err_pct,nonortho_t1,skew_t1,nonortho_t0,nonortho_t20,mesh_t1']
    for n, desc in RUNS:
        b = os.path.join(ROOT, 'cases/L7-P02/runs', fl, n)
        if not os.path.isdir(b): continue
        lt = float(re.sub(r'[^0-9.eE+-]', '', open(b + '/last_time.txt').read().split('=')[-1])) if os.path.exists(b + '/last_time.txt') else 20.0
        te = 10.0 if n.endswith('N2') else 20.0   # the 16 800-cell runs are compared at t = 10 s (uniformN2 was stopped there to save time)
        if lt < te - 0.01:
            rows.append(f'{n},{desc},failed at t = {lt:.2f} s,–,–,–,–,–,–,–,–,–,mesh motion failed'); continue
        c = series(b + '/coeffs.dat'); pr = series(b + '/probes_p.dat')
        hd = [l for l in open(b + '/coeffs.dat') if l.startswith('# Time')][0].split()[1:]
        icd, icl = hd.index('Cd'), hd.index('Cl')
        i = np.searchsorted(c[:, 0], te - 1e-9); i = min(i, len(c) - 1); j = min(np.searchsorted(pr[:, 0], te - 1e-9), len(pr) - 1)
        cd, cl = c[i, icd], c[i, icl]; dp = pr[j, 1] - pr[j, 2]
        q1, q0, q20 = quality(b + '/checkMesh_t1.log'), quality(b + '/checkMesh_t0.log'), quality(b + f'/checkMesh_t{te:g}.log')
        rows.append(f'{n},{desc},{cd:.4f},{100*(cd-CD)/CD:.3f},{cl:.5f},{100*(cl-CL)/CL:.1f},{dp:.5f},{100*(dp-DP)/DP:.2f},{q1[0]:.1f},{q1[1]:.3f},{q0[0]:.1f},{q20[0]:.1f},{q1[2]}')
    open(f'{PAGE}/data/runs_{fl}.csv', 'w').write('\n'.join(rows) + '\n'); print('\n'.join(rows))
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fig, ax = plt.subplots(2, 1, figsize=(6.4, 5.4), sharex=True)
for n, lab in (('static', 'no motion'), ('uniform', 'uniform'), ('quadInvDist', 'quadratic inverseDistance'), ('uniformH2', 'uniform, move 0.1 m')):
    b = os.path.join(ROOT, 'cases/L7-P02/runs/esi-v2412', n)
    if os.path.isdir(b):
        c = series(b + '/coeffs.dat'); ax[0].plot(c[:, 0], c[:, 1], lw=1, label=lab); ax[1].plot(c[:, 0], c[:, 4], lw=1, label=lab)
ax[0].axhline(CD, color='k', ls='--', lw=.8, label='DFG 2D-1'); ax[1].axhline(CL, color='k', ls='--', lw=.8)
ax[0].set_ylabel('C_D'); ax[1].set_ylabel('C_L'); ax[1].set_xlabel('t  [s]'); ax[0].legend(frameon=False, fontsize=8)
ax[1].set_ylim(-0.6, 0.6)
for a in ax: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p02-coeffs.svg')
