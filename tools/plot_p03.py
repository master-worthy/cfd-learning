#!/usr/bin/env python3
"""L1-P03: compare the OpenFOAM laminar-pipe runs with Hagen-Poiseuille and with the Durst et al. (2005) entrance-length correlation.

Exact (D = 1, R = 0.5, mu = 0.01, Ubar = 1):  u = 2 Ubar (1 - (r/R)^2),  dp/dx = -32 mu Ubar / D^2 = -0.32,  tau_w = 8 mu Ubar / D = 0.08,
u_max = 2,  Darcy f = 64 / Re = 0.64.
Durst et al. 2005, pipe (as quoted in arXiv:1707.04947, Eq. 2a): L/D = [0.619^1.6 + (0.0567 Re)^1.6]^(1/1.6).
Inputs:  cases/L1-P03/runs/<tag>/   (tools/run_p03.sh)
Usage (repository root): python tools/plot_p03.py [esi-v2412]
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L1/P03-laminar-pipe')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L1-P03/runs', TAG)
NY = (10, 20, 40)
MESH = {10: '#9ec3e6', 20: '#4f8fcf', 40: '#0f2f57'}
R, MU, UBAR, RE = 0.5, 0.01, 1.0, 100.0
EX = {'dpdx': -32 * MU * UBAR / (2 * R) ** 2, 'tau_w': 8 * MU * UBAR / (2 * R), 'umax': 2 * UBAR}
DURST = (0.619 ** 1.6 + (0.0567 * RE) ** 1.6) ** (1 / 1.6)
XREAD = 12.0


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig); print('wrote fig/' + name)


def load(case, ny, name):
    return np.loadtxt(os.path.join(RUN, f'{case}_ny{ny}', name))


def quantities(case, ny):
    c = load(case, ny, 'centreline_p_U.xy'); x, p, u = c[:, 0], c[:, 1], c[:, 2]
    k = (x >= 9) & (x <= 13)
    G = np.polyfit(x[k], p[k], 1)[0]                     # dp/dx (kinematic = Pa/m with rho = 1)
    uc = np.interp(XREAD, x, u)
    i = np.argmax(u >= 0.99 * uc); L99 = np.interp(0.99 * uc, u[i - 1:i + 1], x[i - 1:i + 1])
    last = [l for l in open(os.path.join(RUN, f'{case}_ny{ny}', 'wallShearStress.dat')) if not l.startswith('#')][-1]
    tw = abs(float(last.split('\t')[3].strip('( ').split()[0]))   # smallest |tau| on the wall = fully developed value
    return dict(dpdx=G, tau_w=tw, umax=uc, L99=L99, force_balance=-G * R / (2 * tw))


Q = {ny: quantities('developing', ny) for ny in NY}
S = quantities('developing-simpleFoam', 20)
with open(os.path.join(DATA, f'key_quantities_{TAG}.csv'), 'w') as fh:
    fh.write(f'# L1-P03 laminar pipe, Re_D = 100, OpenFOAM {TAG}. icoFoam on ny = 10/20/40 cells across the radius (x15 along); GCI after Celik et al. 2008 (r = 2)\n')
    fh.write(f'# read at x = {XREAD:g} m (fully developed); L99 = distance where the centreline speed reaches 99 % of its developed value\n')
    fh.write('# force_balance = (-dp/dx) R / (2 tau_w): 1 when the pressure force and the wall friction balance\n')
    fh.write('quantity,reference,ny10,ny20,ny40,observed_order,extrapolated,GCI_fine_percent,ny40_vs_reference_percent,simpleFoam_ny20\n')
    for q, ref in (('dpdx', EX['dpdx']), ('tau_w', EX['tau_w']), ('umax', EX['umax']), ('L99', DURST), ('force_balance', 1.0)):
        v = [Q[n][q] for n in NY]; g = gci(v[2], v[1], v[0])
        fh.write(f"{q},{ref:.5g},{v[0]:.5f},{v[1]:.5f},{v[2]:.5f},{g['p']:.2f}{' (osc)' if g['osc'] else ''},{g['fext']:.5f},{100*g['gci']:.3f},"
                 f"{100*(v[2]-ref)/abs(ref):+.2f},{S[q]:.5f}\n")
print(open(os.path.join(DATA, f'key_quantities_{TAG}.csv')).read())

# profile at x = 12 vs exact
fig, ax = plt.subplots(figsize=(5.2, 4.0))
rr = np.linspace(0, R, 100)
ax.plot(2 * UBAR * (1 - (rr / R) ** 2), rr, color=INK, lw=1.5, label='Hagen–Poiseuille (exact)')
a = load('developing', 20, 'profile_p_U.xy')[::5]
ax.plot(a[:, 2], a[:, 0], 'o', color=ORANGE, ms=6, mec='white', mew=1.2, label='icoFoam, 20 cells across R')
b = load('developing-simpleFoam', 20, 'profile_p_U.xy')[2::5]
ax.plot(b[:, 2], b[:, 0], 'x', color=BLUE, ms=6, mew=1.5, label='simpleFoam, same mesh')
ax.set_xlabel('u [m/s]'); ax.set_ylabel('r [m]'); ax.set_title('Profile at x = 12 m: both solvers look right'); ax.legend(fontsize=8.5, loc='upper right')
save(fig, 'p03-profile.svg')

# pressure along the axis: the two solvers differ
fig, ax = plt.subplots(figsize=(6.8, 3.8))
c = load('developing', 20, 'centreline_p_U.xy'); ax.plot(c[:, 0], c[:, 1], color=ORANGE, lw=2, label=f"icoFoam: dp/dx = {Q[20]['dpdx']:.4f} Pa/m")
c = load('developing-simpleFoam', 20, 'centreline_p_U.xy'); ax.plot(c[:, 0], c[:, 1], color=BLUE, lw=2, ls='--', label=f"simpleFoam: dp/dx = {S['dpdx']:.4f} Pa/m")
xx = np.array([0, 15]); ax.plot(xx, -EX['dpdx'] * (15 - xx), ':', color=INK, lw=1.2, label='slope of the exact −0.32 Pa/m')
ax.set_xlabel('x [m]'); ax.set_ylabel('p (gauge) on the axis [Pa]'); ax.set_title('…but the pressure drop is not the same (same mesh, same profile)')
ax.legend(fontsize=8.5); ax.set_xlim(0, 15)
save(fig, 'p03-pressure.svg')

# centreline development
fig, ax = plt.subplots(figsize=(6.8, 3.8))
for n in NY:
    c = load('developing', n, 'centreline_p_U.xy'); ax.plot(c[:, 0], c[:, 2], color=MESH[n], lw=1.8, label=f'icoFoam, {n} cells across R')
ax.axhline(2, color=INK, lw=1, ls='--')
ax.axvline(Q[40]['L99'], color=ORANGE, lw=1.3); ax.annotate(f"99 % at x = {Q[40]['L99']:.2f} D", (Q[40]['L99'], 1.5), xytext=(6, 0), textcoords='offset points', fontsize=8.5, color=INK)
ax.plot(DURST, 0.99 * 2, 'D', color=NAVY, ms=7, label=f'Durst et al. (2005) correlation: {DURST:.2f} D')
ax.set_xlabel('x [m] (= x / D)'); ax.set_ylabel('centreline u [m/s]'); ax.set_title('Developing pipe flow, Re = 100'); ax.set_xlim(0, 15)
ax.legend(fontsize=8.5, loc='center right')
save(fig, 'p03-developing.svg')

# exact profile file (CSV and Fluent XY)
rs = np.linspace(0, R, 21)
with open(os.path.join(DATA, 'exact_profile.csv'), 'w') as fh:
    fh.write('# Hagen-Poiseuille, R = 0.5 m, Ubar = 1 m/s: u = 2 (1 - (r/R)^2)\nr,u\n')
    for r in rs: fh.write(f'{r:.3f},{2*(1-(r/R)**2):.6f}\n')
ref = os.path.join(ROOT, 'cases/L1-P03/reference'); os.makedirs(ref, exist_ok=True)
with open(os.path.join(ref, 'exact_pipe_profile_for_fluent.xy'), 'w') as fh:
    fh.write('(title "Hagen-Poiseuille u, R=0.5 m, Ubar=1 m/s")\n(labels "Axial Velocity" "Radial Coordinate")\n(\n')
    for r in rs: fh.write(f'{2*(1-(r/R)**2):.6f} {r:.4f}\n')
    fh.write(')\n')
