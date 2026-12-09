#!/usr/bin/env python3
"""L4-P05: sliding-mesh (AMI) circular Couette runs against the exact solution u_theta = A r + B / r.
Reads cases/L4-P05/runs/<tag>/<run>/{U.gz, C.gz, moment.dat}. Torque per metre = 10 x moment (depth 0.1 m).
Usage (repository root): python tools/plot_l4p05.py [esi-v2412]
"""
import csv, gzip, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
from gci_celik2008 import gci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L4/P05-sliding-mesh')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L4-P05/runs', TAG)
R1, RI, R2, NU, OM = 0.5, 0.75, 1.0, 0.05, 1.0
A = -OM * R1 ** 2 / (R2 ** 2 - R1 ** 2); B = OM * R1 ** 2 * R2 ** 2 / (R2 ** 2 - R1 ** 2)
TQ = 4 * math.pi * NU * OM * R1 ** 2 * R2 ** 2 / (R2 ** 2 - R1 ** 2)     # per metre, = pi / 15
RUNS = [('slideN1', 'sliding N1', 1), ('slideN2', 'sliding N2', 2), ('slideN4', 'sliding N4', 4),
        ('staticN2', 'AMI without motion N2', 2), ('conformN2', 'sliding with equal counts N2', 2)]


def internal(path, vec):
    s = gzip.open(path, 'rt').read(); s = s[s.index('internalField'):]
    m = re.search(r'List<\w+>\s*(\d+)\s*\(', s); n = int(m.group(1)); body = s[m.end():]
    if vec: return np.array([[float(v) for v in t.split()] for t in re.findall(r'\(([^()]+)\)', body)[:n]])
    return np.array([float(v) for v in body.split(')')[0].split()][:n])


def load(name):
    d = os.path.join(RUN, name)
    U, C = internal(f'{d}/U.gz', True), internal(f'{d}/C.gz', True)
    r = np.hypot(C[:, 0], C[:, 1]); ut = (-C[:, 1] * U[:, 0] + C[:, 0] * U[:, 1]) / r; ur = (C[:, 0] * U[:, 0] + C[:, 1] * U[:, 1]) / r
    ex = A * r + B / r
    m = np.loadtxt(f'{d}/moment.dat', comments='#')
    t, mz = m[:, 0], -10 * m[:, 3]
    last = t > t[-1] - 2.0
    ins, out = r < RI, r > RI
    ri, ro = r[ins].max(), r[out].min()
    ui, uo = ut[ins & (r > ri - 1e-4)].mean(), ut[out & (r < ro + 1e-4)].mean()
    u_mid = ui + (uo - ui) * (RI - ri) / (ro - ri)               # linear between the two cell rows next to the interface
    return dict(r=r, ut=ut, ex=ex, u_mid=u_mid, err_max=np.max(np.abs(ut - ex)) / (OM * R1), err_rms=np.sqrt(np.mean((ut - ex) ** 2)) / (OM * R1),
                ur_max=np.max(np.abs(ur)) / (OM * R1), torque=mz[-1], t=t, mz=mz, fluct=(mz[last].max() - mz[last].min()) / TQ)


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    R = {n: load(n) for n, _, _ in RUNS if os.path.exists(os.path.join(RUN, n, 'U.gz'))}
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write('# pimpleFoam with a rotating inner ring and a cyclicAMI interface at r = 0.75 m (OpenFOAM ESI v2412), t = 10 s; torque per metre on the inner cylinder; velocity errors relative to Omega R1 = 0.5 m/s; fluctuation = (max - min) of the torque over the last 2 s / exact torque\n')
        w = csv.writer(fh); w.writerow(('run', 'description', 'cells', 'torque_Nm_per_m', 'torque_err_pct', 'torque_fluct_pct', 'u_theta_max_err_pct', 'u_theta_rms_err_pct', 'u_r_max_pct', 'u_theta_at_interface', 'u_interface_err_pct'))
        w.writerow(('exact', 'u_theta = A r + B/r', '', f'{TQ:.6f}', '0', '0', '0', '0', '0', f'{A * RI + B / RI:.6f}', '0'))
        for n, desc, N in RUNS:
            if n not in R: continue
            r = R[n]
            cells = 4 * N * N * 10 * ((30 if 'conform' in n else 24) + 30)
            w.writerow((n, desc, cells, f"{r['torque']:.6f}", f"{100 * (r['torque'] / TQ - 1):.3f}", f"{100 * r['fluct']:.1e}",
                        f"{100 * r['err_max']:.3f}", f"{100 * r['err_rms']:.3f}", f"{100 * r['ur_max']:.3f}", f"{r['u_mid']:.6f}", f"{100 * (r['u_mid'] / (A * RI + B / RI) - 1):.3f}"))
    for n, r in R.items(): print(n, round(r['torque'], 6), round(100 * (r['torque'] / TQ - 1), 3), round(100 * r['fluct'], 4), round(100 * r['err_max'], 3), round(100 * r['ur_max'], 3))
    if all(k in R for k in ('slideN1', 'slideN2', 'slideN4')):
        f = [R[k]['torque'] for k in ('slideN1', 'slideN2', 'slideN4')]; g = gci(f[2], f[1], f[0])
        with open(os.path.join(DATA, f'gci_{TAG}.csv'), 'w', newline='') as fh:
            fh.write('# Sliding runs N1 / N2 / N4 (all counts and the time step refined by 2); GCI after Celik et al. 2008\n')
            fh.write('quantity,exact,N1,N2,N4,observed_order,extrapolated,GCI_fine_percent\n')
            fh.write(f"torque per metre,{TQ:.6f},{f[0]:.6f},{f[1]:.6f},{f[2]:.6f},{g['p']:.2f},{g['fext']:.6f},{100 * g['gci']:.4f}\n")
        print(g)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    cols = {'slideN1': '#9ec3e6', 'slideN2': '#4f8fcf', 'slideN4': '#0f2f57', 'staticN2': '#888888', 'conformN2': '#2166ac'}
    for n, desc, N in RUNS:
        if n not in R: continue
        r = R[n]; o = np.argsort(r['r']); rb = np.linspace(R1, R2, 21); idx = np.digitize(r['r'], rb)
        e = [np.max(np.abs((r['ut'] - r['ex'])[idx == k])) / (OM * R1) * 100 if np.any(idx == k) else np.nan for k in range(1, len(rb))]
        ax.plot(0.5 * (rb[1:] + rb[:-1]), e, color=cols[n], lw=1.6, ls='--' if 'static' in n else '-', label=desc)
    ax.axvline(RI, color=ORANGE, lw=1, ls=':', label='sliding interface')
    ax.set_yscale('log'); ax.set_xlabel('r (m)'); ax.set_ylabel('max |u_θ − exact| / ΩR₁ (%)'); ax.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, 'l4p05-error.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for n in ('slideN1', 'slideN2', 'slideN4'):
        if n in R: ax.plot(R[n]['t'], R[n]['mz'] / TQ, color=cols[n], lw=1.4, label=dict((a, b) for a, b, c in RUNS)[n])
    ax.axhline(1, color=ORANGE, lw=1, ls='--', label='exact steady torque')
    ax.set_xlabel('t (s)'); ax.set_ylabel('torque / exact'); ax.set_xlim(0, 10); ax.set_ylim(0.9, 2.5); ax.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, 'l4p05-torque.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figures')


if __name__ == '__main__':
    main()
