#!/usr/bin/env python3
"""L2-P02: compare RANS channel runs with the Moser, Kim & Mansour DNS at Re_tau = 392.24.

Units: h = 1, nu = 1/392.24, Ub = 17.5448, so the DNS u_tau = 1. The model's u_tau = sqrt(pressure gradient) (force balance
G h = tau_w for the half channel), checked against the wall shear stress.
Usage (repository root): python tools/plot_l2p02.py [esi-v2412]
"""
import csv, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L2/P02-turbulent-channel')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L2-P02/runs', TAG)
RETAU, UB = 392.24, 17.5448
NU = 1 / RETAU
SST, KE = (40, 80, 160), (3, 6, 12)
MESH = {40: '#9ec3e6', 80: '#4f8fcf', 160: '#0f2f57'}


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig); print('wrote fig/' + name)


def internal(path, vec):
    s = open(path).read(); i = s.index('internalField'); m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(s, i)
    j = m.end(); n = int(m.group(1)); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(s[e], 0); e += 1
    body = s[j:e - 1]
    if vec:
        return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', body)])
    return np.array([float(x) for x in body.split()])


def run(case, ny):
    d = os.path.join(RUN, f'{case}_ny{ny}')
    U = internal(f'{d}/U', True)[:, 0]; y = internal(f'{d}/C', True)[:, 1]; k = internal(f'{d}/k', False)
    with gzip.open(f'{d}/log.simpleFoam.gz', 'rt') as fh:
        G = float(re.findall(r'pressure gradient = ([-0-9.e+]+)', fh.read())[-1])
    last = [l for l in open(f'{d}/wallShearStress.dat') if not l.startswith('#')][-1]
    tw = abs(float(last.split('\t')[2].strip('( ').split()[0]))
    o = np.argsort(y)
    return dict(y=y[o], U=U[o], k=k[o], G=G, tau=tw, utau=np.sqrt(G), y1p=y[o][0] * np.sqrt(G) / NU)


with open(os.path.join(DATA, 'mkm_chan395.csv')) as fh:
    D = list(csv.DictReader(l for l in fh if not l.startswith('#')))
dyp = np.array([float(r['yplus']) for r in D]); dU = np.array([float(r['Uplus']) for r in D]); dk = np.array([float(r['kplus']) for r in D])
DNS = dict(utau=1.0, Cf=2 / UB ** 2, Uc_Ub=dU[-1] / UB)

R = {('sst', n): run('sst', n) for n in SST}; R.update({('kepsWF', n): run('kepsWF', n) for n in KE})
rows = []
for (c, n), r in R.items():
    rows.append(dict(case=c, ny=n, first_cell_yplus=r['y1p'], utau=r['utau'], utau_from_wall=np.sqrt(r['tau']),
                     Cf=2 * r['G'] / UB ** 2, Uc_over_Ub=r['U'][-1] / UB, utau_err_pct=100 * (r['utau'] - 1)))
with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w') as fh:
    fh.write(f'# L2-P02 RANS runs, OpenFOAM {TAG}. DNS (Moser, Kim & Mansour): u_tau = 1, Cf = {DNS["Cf"]:.5f}, Uc/Ub = {DNS["Uc_Ub"]:.4f}\n')
    fh.write('# utau = sqrt(meanVelocityForce pressure gradient); utau_from_wall = sqrt(wall shear stress); Uc_over_Ub uses the cell nearest the centreline\n')
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader()
    for r in rows: w.writerow({k: (f'{v:.5g}' if isinstance(v, float) else v) for k, v in r.items()})
print(open(os.path.join(DATA, f'run_{TAG}.csv')).read())
v = [R[('sst', n)]['utau'] for n in SST]; g = gci(v[2], v[1], v[0])
print('SST utau GCI', g)
with open(os.path.join(DATA, f'gci_sst_{TAG}.csv'), 'w') as fh:
    fh.write('# k-omega SST, u_tau on ny = 40/80/160 (grading 60), GCI after Celik et al. 2008\nquantity,DNS,ny40,ny80,ny160,observed_order,extrapolated,GCI_fine_percent\n')
    fh.write(f"u_tau,1,{v[0]:.5f},{v[1]:.5f},{v[2]:.5f},{g['p']:.2f},{g['fext']:.5f},{100*g['gci']:.2f}\n")

# U+ vs y+
fig, ax = plt.subplots(figsize=(6.8, 4.4))
ax.semilogx(dyp[1:], dU[1:], color=INK, lw=2.2, label='DNS, Moser, Kim & Mansour')
r = R[('sst', 160)]; ax.semilogx(r['y'] / NU * r['utau'], r['U'] / r['utau'], '--', color=BLUE, lw=1.8, label='k-ω SST, 160 cells (wall-resolved)')
for n, mk in ((6, 'o'), (3, 's')):
    r = R[('kepsWF', n)]; ax.semilogx(r['y'] / NU * r['utau'], r['U'] / r['utau'], mk, color=ORANGE, ms=6, mec='white', mew=1, ls='-', lw=1,
                                      label=f'k-ε + wall functions, {n} cells (first y+ ≈ {r["y1p"]:.0f})')
ax.set_xlabel('y+ = y u_τ / ν'); ax.set_ylabel('U+ = U / u_τ'); ax.set_xlim(0.1, 500); ax.set_ylim(0, 25)
ax.set_title('Mean velocity in wall units (each model scaled by its own u_τ)'); ax.legend(fontsize=8, loc='upper left')
save(fig, 'l2p02-uplus.svg')

# k+
fig, ax = plt.subplots(figsize=(6.8, 3.8))
ax.semilogx(dyp[1:], dk[1:], color=INK, lw=2.2, label='DNS k+')
r = R[('sst', 160)]; ax.semilogx(r['y'] / NU * r['utau'], r['k'] / r['utau'] ** 2, '--', color=BLUE, lw=1.8, label='k-ω SST, 160 cells')
r = R[('kepsWF', 6)]; ax.semilogx(r['y'] / NU * r['utau'], r['k'] / r['utau'] ** 2, 'o', color=ORANGE, ms=6, mec='white', mew=1, label='k-ε + wall functions, 6 cells')
ax.set_xlabel('y+'); ax.set_ylabel('k+ = k / u_τ²'); ax.set_xlim(0.1, 500); ax.set_title('Turbulent kinetic energy: the near-wall peak is where RANS struggles')
ax.legend(fontsize=8)
save(fig, 'l2p02-kplus.svg')
