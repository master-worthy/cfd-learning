#!/usr/bin/env python3
"""L1-P04: compare the OpenFOAM flat-plate runs with the Blasius solution (Hatta et al. 1985, Table 1).

Blasius results used (normalisation 2f''' + f f'' = 0, eta = y sqrt(U/(nu x))):
  Cf sqrt(Re_x) = 2 f''(0) = 0.664115      delta* sqrt(U/(nu x)) = 1.7207876      theta sqrt(U/(nu x)) = 2 f''(0) = 0.664115
Inputs:  cases/L1-P04/runs/<tag>/{coarse,medium,fine}/   (tools/run_p04.sh)
Outputs: src/content/problems/L1/P04-flat-plate/{data,fig}/
Usage (repository root): python tools/plot_p04.py [esi-v2412]
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L1/P04-flat-plate')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L1-P04/runs', TAG)
NU, U = 1e-4, 1.0
FPP0, DSTAR = 0.33205734, 1.7207876
CF_B = 2 * FPP0
MESHES = ('coarse', 'medium', 'fine')
MESH = {'coarse': '#9ec3e6', 'medium': '#4f8fcf', 'fine': '#0f2f57'}


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig); print('wrote fig/' + name)


def blasius():
    with open(os.path.join(DATA, 'blasius_hatta1985.csv')) as fh:
        r = list(csv.DictReader(l for l in fh if not l.startswith('#')))
    return np.array([float(x['eta']) for x in r]), np.array([float(x['u_over_U']) for x in r])


def shear(m):
    a = np.loadtxt(os.path.join(RUN, m, 'wall_shear.csv'), delimiter=',', comments=('#', 'x'))
    return a[:, 0], a[:, 1]


def profile(m, x):
    a = np.loadtxt(os.path.join(RUN, m, f'x{int(x*100):03d}_U.xy')); return a[:, 0], a[:, 1]


def cf_at(m, x):
    xs, tw = shear(m); return np.interp(x, xs, 2 * tw / U**2) * np.sqrt(U * x / NU)


def edge(m, x):
    """Integrate up to eta = 8 (well outside the layer) and use the velocity there as the edge velocity u_e:
    the computed free stream is about 1 % faster than U because the domain is finite (see the answer key)."""
    y, u = profile(m, x); d = np.sqrt(NU * x / U); k = y <= 8 * d
    return y[k], u[k], u[k][-1], d


def dstar_at(m, x):
    y, u, ue, d = edge(m, x); return np.trapezoid(1 - u / ue, y) / d


def theta_at(m, x):
    y, u, ue, d = edge(m, x); return np.trapezoid(u / ue * (1 - u / ue), y) / d


def ue_at(m, x):
    return edge(m, x)[2]


eb, ub = blasius()
rows = []
for q, fn, x, ref in (('Cf_sqrtRex_x0.5', cf_at, 0.5, CF_B), ('Cf_sqrtRex_x0.8', cf_at, 0.8, CF_B),
                      ('dstar_scaled_x0.8', dstar_at, 0.8, DSTAR), ('theta_scaled_x0.8', theta_at, 0.8, CF_B),
                      ('edge_velocity_x0.8', ue_at, 0.8, U)):
    v = [fn(m, x) for m in MESHES]
    g = gci(v[2], v[1], v[0])
    rows.append(dict(quantity=q, blasius=ref, coarse=v[0], medium=v[1], fine=v[2], p=g['p'], ext=g['fext'], gci=100 * g['gci'],
                     dev_fine=100 * (v[2] - ref) / ref, osc=g['osc']))
with open(os.path.join(DATA, f'key_quantities_{TAG}.csv'), 'w') as fh:
    fh.write(f'# OpenFOAM {TAG}, flat plate Re_L = 1e4; meshes coarse/medium/fine (each direction x2); GCI after Celik et al. 2008 (r = 2)\n')
    fh.write('# Cf_sqrtRex = Cf * sqrt(U x / nu); dstar_scaled and theta_scaled = thickness / sqrt(nu x / U), integrated to eta = 8 with u_e = u(eta = 8). Blasius from Hatta et al. 1985 Table 1 constants\n')
    fh.write('quantity,Blasius,coarse,medium,fine,observed_order,extrapolated,GCI_fine_percent,fine_vs_Blasius_percent\n')
    for r in rows:
        fh.write(f"{r['quantity']},{r['blasius']:.6f},{r['coarse']:.5f},{r['medium']:.5f},{r['fine']:.5f},"
                 f"{r['p']:.2f}{' (oscillatory)' if r['osc'] else ''},{r['ext']:.5f},{r['gci']:.3f},{r['dev_fine']:+.2f}\n")
print(open(os.path.join(DATA, f'key_quantities_{TAG}.csv')).read())

# profile deviation at x = 0.8 at the Blasius stations
y, u = profile('fine', 0.8); eta = y / np.sqrt(NU * 0.8 / U)
dev = np.max(np.abs(np.interp(eb, eta, u) - ub)); print('max |u/U - Blasius| at x = 0.8 (fine):', round(dev, 4))
with open(os.path.join(DATA, f'profile_x0.8_{TAG}.csv'), 'w') as fh:
    fh.write(f'# u/U at x = 0.8 m (Re_x = 8000) at the Blasius stations, OpenFOAM {TAG}; Blasius from Hatta et al. 1985 Table 1\n')
    fh.write('eta,Blasius,coarse,medium,fine\n')
    cols = {}
    for m in MESHES:
        y, u = profile(m, 0.8); cols[m] = np.interp(eb, y / np.sqrt(NU * 0.8 / U), u)
    for i, e in enumerate(eb):
        fh.write(f'{e:.1f},{ub[i]:.6f},' + ','.join(f'{cols[m][i]:.5f}' for m in MESHES) + '\n')

# Figure: profiles at three stations collapse on Blasius
fig, ax = plt.subplots(figsize=(5.6, 4.4))
ee = np.linspace(0, 8, 200)
for x, mk in zip((0.25, 0.5, 0.8), ('-', '--', ':')):
    y, u = profile('fine', x); ax.plot(u, y / np.sqrt(NU * x / U), mk, color=BLUE, lw=1.8, label=f'OpenFOAM fine, x = {x} m (Re_x = {x/NU:.0f})')
ax.plot(ub, eb, 'D', color=ORANGE, ms=6, mec='white', mew=1, label='Blasius (Hatta et al. 1985, Table 1)')
ax.set_ylim(0, 8); ax.set_xlabel('u / U'); ax.set_ylabel('η = y √(U / νx)'); ax.set_title('Velocity profiles collapse onto one curve')
ax.legend(fontsize=8, loc='upper left')
save(fig, 'p04-profiles.svg')

# Figure: Cf sqrt(Re_x) along the plate
fig, ax = plt.subplots(figsize=(7.2, 3.9))
for m in MESHES:
    xs, tw = shear(m); k = xs > 0.01
    ax.plot(xs[k] / NU, 2 * tw[k] * np.sqrt(xs[k] / NU), color=MESH[m], lw=1.8, label=f'OpenFOAM {m}')
ax.axhline(CF_B, color=ORANGE, lw=1.6, ls='--', label='Blasius 0.664')
ax.set_xlabel('Re_x = U x / ν'); ax.set_ylabel('Cf √Re_x'); ax.set_title('Skin friction along the plate'); ax.set_ylim(0.6, 0.75)
ax.legend(fontsize=8.5, ncol=2)
save(fig, 'p04-cf.svg')
