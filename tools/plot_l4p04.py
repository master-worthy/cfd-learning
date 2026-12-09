#!/usr/bin/env python3
"""L4-P04: laminar circular Couette flow, simpleFoam runs against the exact solution.

Exact (R1 = 0.5, R2 = 1, Omega1 = 1, outer at rest, mu = 0.05, rho = 1):
  u_theta = A r + B/r, A = -Omega R1^2/(R2^2 - R1^2), B = Omega R1^2 R2^2/(R2^2 - R1^2)
  torque on the inner cylinder per unit length T' = 4 pi mu Omega R1^2 R2^2/(R2^2 - R1^2)
  pressure from dp/dr = rho u^2/r: p(r) = rho (A^2 r^2/2 + 2 A B ln r - B^2/(2 r^2)) + const
Usage (repository root): python tools/plot_l4p04.py [esi-v2412]
"""
import csv, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L4/P04-taylor-couette')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L4-P04/runs', TAG)
R1, R2, OM, MU, DEPTH = 0.5, 1.0, 1.0, 0.05, 0.1
A = -OM * R1 ** 2 / (R2 ** 2 - R1 ** 2); B = OM * R1 ** 2 * R2 ** 2 / (R2 ** 2 - R1 ** 2)
TQ = 4 * math.pi * MU * OM * R1 ** 2 * R2 ** 2 / (R2 ** 2 - R1 ** 2)
NRS = (10, 20, 40)
MESH = {10: '#9ec3e6', 20: '#4f8fcf', 40: '#0f2f57'}
ut = lambda r: A * r + B / r
pex = lambda r: A * A * r * r / 2 + 2 * A * B * np.log(r) - B * B / (2 * r * r)


def internal(path, vec):
    s = open(path).read(); i = s.index('internalField'); m = re.compile(r'List<\w+>\s*(\d+)\s*\(').search(s, i)
    j = m.end(); depth, e = 1, j
    while depth:
        depth += {'(': 1, ')': -1}.get(s[e], 0); e += 1
    body = s[j:e - 1]
    if vec:
        return np.array([[float(x) for x in v.split()] for v in re.findall(r'\(([^()]+)\)', body)])
    return np.array([float(x) for x in body.split()])


def load(nr):
    d = os.path.join(RUN, f'nr{nr}')
    U = internal(f'{d}/U', True); C = internal(f'{d}/C', True); p = internal(f'{d}/p', False)
    r = np.hypot(C[:, 0], C[:, 1]); u = (-C[:, 1] * U[:, 0] + C[:, 0] * U[:, 1]) / r; ur = (C[:, 0] * U[:, 0] + C[:, 1] * U[:, 1]) / r
    tq = abs(float([l for l in open(f'{d}/moment.dat') if not l.startswith('#')][-1].split()[3])) / DEPTH
    # radial profile: average over each ring of cells (all cells at the same radius)
    rr = np.round(r, 8); rings = np.unique(rr)
    ur_ring = np.array([u[rr == x].mean() for x in rings]); p_ring = np.array([p[rr == x].mean() for x in rings])
    return dict(r=rings, u=ur_ring, p=p_ring, tq=tq, u_max_err=np.max(np.abs(u - ut(r))), ur_max=np.max(np.abs(ur)),
                u075=np.interp(0.75, rings, ur_ring), dp=p_ring[-1] - p_ring[0], dp_exact=pex(rings[-1]) - pex(rings[0]))


def main():
    R = {n: load(n) for n in NRS}
    rows = [dict(run='exact', cells='', torque_per_m=f'{TQ:.6f}', u_theta_r075=f'{ut(0.75):.6f}', dp_outer_inner_cells='', dp_exact_same_radii='', max_u_theta_error='', max_u_r='')]
    for n, r in R.items():
        rows.append(dict(run=f'nr{n}', cells=f'{4 * int(n * 1.2)}x{n}', torque_per_m=f"{r['tq']:.6f}", u_theta_r075=f"{r['u075']:.6f}",
                         dp_outer_inner_cells=f"{r['dp']:.6f}", dp_exact_same_radii=f"{r['dp_exact']:.6f}",
                         max_u_theta_error=f"{r['u_max_err']:.2e}", max_u_r=f"{r['ur_max']:.1e}"))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# simpleFoam (OpenFOAM ESI v2412), laminar; torque per metre from the forces function object on the inner wall; dp between the innermost and outermost ring of cells\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r_ in rows: print(r_)
    f = [R[n]['tq'] for n in NRS]; res = gci(f[2], f[1], f[0])
    with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# Torque per metre on the inner cylinder, meshes 48x10 / 96x20 / 192x40, GCI after Celik et al. 2008\n')
        fh.write('quantity,exact,nr10,nr20,nr40,observed_order,extrapolated,GCI_fine_percent\n')
        fh.write(f"torque_per_m,{TQ:.6f},{f[0]:.6f},{f[1]:.6f},{f[2]:.6f},{res['p']:.2f},{res['fext']:.6f},{100 * res['gci']:.3f}\n")
    print(res)
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.7))
    rs = np.linspace(R1, R2, 200)
    a.plot(rs, ut(rs), color=INK, lw=1.2, label='exact')
    for n in NRS:
        a.plot(R[n]['r'], R[n]['u'], 'o', color=MESH[n], ms=4 if n < 40 else 2.5, label=f'{n} cells across the gap')
        b.plot(R[n]['r'], 100 * (R[n]['u'] - ut(R[n]['r'])) / (OM * R1), color=MESH[n], lw=1.8, label=f'{n} cells')
    a.set_xlabel('r (m)'); a.set_ylabel('u_θ (m/s)'); a.legend(frameon=False, fontsize=8)
    b.axhline(0, color=INK, lw=0.6); b.set_xlabel('r (m)'); b.set_ylabel('u_θ error (% of ΩR₁)'); b.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, 'l4p04-profile.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figure')


if __name__ == '__main__':
    main()
