#!/usr/bin/env python3
"""L1-P02: compare the OpenFOAM runs with the exact Couette and Poiseuille solutions, write data CSVs and figures.

Exact solutions (derived in the solution page; H = 1, mu = 0.01, rho = 1, Ubar = 1, U_wall = 1):
  Poiseuille  u = 6 Ubar eta (1 - eta),  dp/dx = -12 mu Ubar / H^2 = -0.12,  tau_w = 6 mu Ubar / H = 0.06,  u_max = 1.5
  Couette     u = U eta,                 tau   = mu U / H = 0.01
Inputs:  cases/L1-P02/runs/<tag>/<case>_ny<N>/   (from tools/run_p02.sh)
Outputs: src/content/problems/L1/P02-couette-poiseuille/{data,fig}/
Usage (repository root): python tools/plot_p02.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK          # shared style (rcParams set on import)
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L1/P02-couette-poiseuille')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L1-P02/runs', TAG)
NY = (20, 40, 80)
MESH = {20: '#9ec3e6', 40: '#4f8fcf', 80: '#0f2f57'}
MU, UBAR, UW = 0.01, 1.0, 1.0
EXACT = {'dpdx': -12 * MU * UBAR, 'tau_w_pois': 6 * MU * UBAR, 'umax': 1.5 * UBAR, 'tau_couette': MU * UW}
u_pois = lambda y: 6 * UBAR * y * (1 - y)
u_cou = lambda y: UW * y


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig); print('wrote fig/' + name)


def xy(case, ny, name):
    return np.loadtxt(os.path.join(RUN, f'{case}_ny{ny}', name))


def wall_tau(case, ny):
    """Last line per patch of wallShearStress.dat -> |tau_x| (rho = 1, so kinematic = dynamic) as (min, max)."""
    out = {}
    for line in open(os.path.join(RUN, f'{case}_ny{ny}', 'wallShearStress.dat')):
        if line.startswith('#'): continue
        m = re.findall(r'\(([^ ]+) ', line); p = line.split()[1]
        out[p] = (abs(float(m[0])), abs(float(m[1])))
    return out


def dpdx(ny):
    with gzip.open(os.path.join(RUN, f'poiseuille_ny{ny}', 'log.simpleFoam.gz'), 'rt') as fh:
        v = re.findall(r'pressure gradient = ([-0-9.e+]+)', fh.read())
    return -float(v[-1])


def interior(a):            # drop the two wall points (y = 0, 1), which cellPoint takes from the wall BC
    return a[(a[:, 0] > 1e-9) & (a[:, 0] < 1 - 1e-9)]


rows, key = [], []
for ny in NY:
    P, C, D = interior(xy('poiseuille', ny, 'profile_U.xy')), interior(xy('couette', ny, 'profile_U.xy')), interior(xy('developing', ny, 'profile_U.xy'))
    tp, tc = wall_tau('poiseuille', ny), wall_tau('couette', ny)
    cl = xy('developing', ny, 'centreline_U.xy')
    i99 = np.argmax(cl[:, 1] >= 0.99 * cl[-1, 1])
    Le = np.interp(0.99 * cl[-1, 1], cl[i99 - 1:i99 + 1, 1], cl[i99 - 1:i99 + 1, 0])
    rows.append(dict(ny=ny,
        pois_max_abs_err_u=np.max(np.abs(P[:, 1] - u_pois(P[:, 0]))),
        pois_dpdx=dpdx(ny), pois_tau_w=tp['bottom'][0], pois_umax=np.interp(0.5, P[:, 0], P[:, 1]),
        couette_max_abs_err_u=np.max(np.abs(C[:, 1] - u_cou(C[:, 0]))), couette_tau=tc['bottom'][0],
        dev_max_abs_err_u_x15=np.max(np.abs(D[:, 1] - u_pois(D[:, 0]))), dev_umax_outlet=cl[-1, 1], dev_L99=Le))

fmt = lambda v: f'{v:.6g}' if isinstance(v, float) else str(v)
with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w') as fh:
    fh.write(f'# L1-P02 OpenFOAM {TAG} results, written by tools/plot_p02.py from cases/L1-P02/runs/{TAG}\n')
    fh.write('# max_abs_err_u: max |u_CFD - u_exact| over 99 interior points of the profile (cellPoint interpolation) [m/s]\n')
    fh.write('# dev_L99: x where the developing-channel centreline speed reaches 99 % of its outlet value [m]\n')
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader()
    for r in rows: w.writerow({k: fmt(v) for k, v in r.items()})

# key quantities with GCI on the three meshes (r = 2)
with open(os.path.join(DATA, f'key_quantities_{TAG}.csv'), 'w') as fh:
    fh.write(f'# Key quantities, OpenFOAM {TAG}, meshes ny = 20/40/80, GCI after Celik et al. 2008 (r = 2, Fs = 1.25)\n')
    fh.write('quantity,exact,ny20,ny40,ny80,observed_order,extrapolated,GCI_fine_percent,error_ny80_percent\n')
    for q, ex in (('pois_dpdx', EXACT['dpdx']), ('pois_tau_w', EXACT['tau_w_pois']), ('pois_umax', EXACT['umax']), ('couette_tau', EXACT['tau_couette'])):
        v = [r[q] for r in rows]
        if max(v) - min(v) < 1e-7 * abs(ex):
            fh.write(f'{q},{ex:g},{v[0]:.8g},{v[1]:.8g},{v[2]:.8g},exact on every mesh,,,{100*abs(v[2]-ex)/abs(ex):.2g}\n'); continue
        g = gci(v[2], v[1], v[0])
        fh.write(f'{q},{ex:g},{v[0]:.8g},{v[1]:.8g},{v[2]:.8g},{g["p"]:.2f},{g["fext"]:.7g},{100*g["gci"]:.3g},{100*abs(v[2]-ex)/abs(ex):.3g}\n')
print(open(os.path.join(DATA, f'key_quantities_{TAG}.csv')).read())
for r in rows: print({k: fmt(v) for k, v in r.items()})

# Figure 1: profiles vs exact
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.6, 4.2), sharey=True)
yy = np.linspace(0, 1, 201)
for ax, case, fn, title in ((a1, 'poiseuille', u_pois, 'Poiseuille (pressure-driven)'), (a2, 'couette', u_cou, 'Couette (top wall moves)')):
    ax.plot(fn(yy), yy, color=INK, lw=1.5, label='exact')
    a = xy(case, 20, 'profile_U.xy')[::4]
    ax.plot(a[:, 1], a[:, 0], 'o', color=ORANGE, ms=6, mec='white', mew=1.2, label='OpenFOAM, ny = 20')
    ax.set_title(title); ax.set_xlabel('u [m/s]')
a1.set_ylabel('y / H'); a1.legend(loc='upper right', fontsize=8.5)
save(fig, 'p02-profiles.svg')

# Figure 2: error of dp/dx and tau_w vs cell size
fig, ax = plt.subplots(figsize=(5.4, 4.0))
h = np.array([1 / n for n in NY])
e = np.array([abs(r['pois_dpdx'] - EXACT['dpdx']) / abs(EXACT['dpdx']) * 100 for r in rows])
ax.loglog(h, e, 'o-', color=BLUE, lw=2, ms=7, mec='white', mew=1.5, label='error in dp/dx, τw and u_max\n(all three are the same here)')
for hi, ei, n in zip(h, e, NY):
    ax.annotate(f'ny = {n}: {ei:.3f} %', (hi, ei), textcoords='offset points', xytext=(8, -4), fontsize=8.5, color=INK)
ax.loglog(h, e[0] * (h / h[0]) ** 2 * 1.6, ':', color=INK, lw=1.2, label='slope 2 (second order)')
ax.set_xlabel('cell height Δy / H'); ax.set_ylabel('error vs exact [%]'); ax.set_title('Poiseuille: error falls with the mesh')
ax.legend(fontsize=8.5, loc='lower right')
save(fig, 'p02-convergence.svg')

# Figure 3: developing channel centreline speed
fig, ax = plt.subplots(figsize=(7.4, 3.8))
for ny in NY:
    cl = xy('developing', ny, 'centreline_U.xy')
    ax.plot(cl[:, 0], cl[:, 1], color=MESH[ny], lw=1.8, label=f'ny = {ny}')
ax.axhline(1.5, color=INK, lw=1, ls='--'); ax.annotate('fully developed: 1.5 m/s', (20, 1.5), xytext=(0, -14), textcoords='offset points', ha='right', fontsize=8.5, color=INK)
ax.axhline(0.99 * 1.5, color='#8a94a6', lw=0.8, ls=':')
L = rows[-1]['dev_L99']; ax.axvline(L, color=ORANGE, lw=1.2); ax.annotate(f'99 % at x ≈ {L:.2f} m', (L, 1.1), xytext=(6, 0), textcoords='offset points', fontsize=8.5, color=INK)
ax.set_xlabel('x [m]'); ax.set_ylabel('centreline u [m/s]'); ax.set_title('Developing channel: centreline speed (uniform 1 m/s inlet)')
ax.set_xlim(0, 20); ax.legend(fontsize=8.5, loc='lower right')
save(fig, 'p02-developing.svg')

# Exact profiles as CSV (for the reference zip) and as Fluent XY files (File > Read in an XY plot)
ys = np.linspace(0, 1, 21)
with open(os.path.join(DATA, 'exact_profiles.csv'), 'w') as fh:
    fh.write('# Exact laminar profiles, H = 1 m, Ubar = 1 m/s (Poiseuille), U_wall = 1 m/s (Couette). u_P = 6 eta (1 - eta), u_C = eta\n')
    fh.write('y,u_poiseuille,u_couette\n')
    for y in ys: fh.write(f'{y:.2f},{u_pois(y):.6f},{u_cou(y):.6f}\n')
ref = os.path.join(ROOT, 'cases/L1-P02/reference'); os.makedirs(ref, exist_ok=True)
for name, fn, title in (('exact_poiseuille_for_fluent.xy', u_pois, 'Exact Poiseuille u'), ('exact_couette_for_fluent.xy', u_cou, 'Exact Couette u')):
    with open(os.path.join(ref, name), 'w') as fh:
        fh.write(f'(title "{title}, H=1 m")\n(labels "X Velocity" "Y")\n(\n')
        for y in ys: fh.write(f'{fn(y):.6f} {y:.4f}\n')
        fh.write(')\n')
print('wrote data/exact_profiles.csv and cases/L1-P02/reference/*.xy')

# Schematic (drawn from the given dimensions only)
from matplotlib.patches import FancyArrowPatch
fig, axs = plt.subplots(1, 2, figsize=(8.6, 2.9))
for ax, title, moving in ((axs[0], 'Poiseuille: fixed walls, flow pushed by dp/dx', False), (axs[1], 'Couette: top wall slides, no dp/dx', True)):
    ax.set_title(title, fontsize=10); ax.axis('off'); ax.set_xlim(-0.35, 2.35); ax.set_ylim(-0.35, 1.4); ax.set_aspect('equal')
    ax.plot([0, 2], [0, 0], color=INK, lw=3); ax.plot([0, 2], [1, 1], color=ORANGE if moving else INK, lw=3 if not moving else 5)
    for x in (0, 2): ax.plot([x, x], [0, 1], color='#8a94a6', lw=1, ls='--')
    ax.text(-0.05, 0.5, 'periodic', rotation=90, ha='right', va='center', fontsize=8.5, color='#4a5568')
    ax.text(2.05, 0.5, 'periodic', rotation=90, ha='left', va='center', fontsize=8.5, color='#4a5568')
    yy = np.linspace(0.1, 0.9, 5)
    for y in yy:
        u = (u_cou(y) if moving else u_pois(y) / 1.5) * 0.9
        ax.add_patch(FancyArrowPatch((0.55, y), (0.55 + u, y), arrowstyle='-|>', mutation_scale=9, color=BLUE, lw=1.4))
    prof = np.linspace(0, 1, 50)
    ax.plot(0.55 + (u_cou(prof) if moving else u_pois(prof) / 1.5) * 0.9, prof, color=BLUE, lw=1.4)
    ax.plot([0.55, 0.55], [0, 1], color=BLUE, lw=0.8)
    ax.annotate('', (2.22, 0), (2.22, 1), arrowprops=dict(arrowstyle='<->', color=INK, lw=1)); ax.text(2.27, 0.5, 'H = 1 m', fontsize=8.5, va='center', color=INK)
    ax.text(1.0, -0.2, 'no-slip wall', ha='center', fontsize=8.5, color=INK)
    if moving:
        ax.add_patch(FancyArrowPatch((0.8, 1.15), (1.4, 1.15), arrowstyle='-|>', mutation_scale=14, color=ORANGE, lw=2))
        ax.text(1.45, 1.15, 'U = 1 m/s', va='center', fontsize=8.5, color=INK)
    else:
        ax.text(1.0, 1.1, 'no-slip wall', ha='center', fontsize=8.5, color=INK)
        ax.text(1.3, 0.18, 'Ū = 1 m/s', ha='left', va='center', fontsize=8.5, color=INK)
save(fig, 'p02-schematic.svg')
