#!/usr/bin/env python3
"""L5-P03: one sphere settling from rest in still water, against the exact Stokes solution.

Stokes (Re -> 0), with buoyancy, no added mass or history force:  v(t) = v_t (1 - exp(-t/tau)),
  tau = rho_p d^2 / (18 mu), v_t = (1 - rho_f/rho_p) g tau.
The drag law used by OpenFOAM's sphereDrag, Cd = 24/Re (1 + Re^(2/3)/6), is also integrated exactly (scipy) to separate
model error from time-integration error. Usage (repository root): python tools/plot_l5p03.py [esi-v2412]
"""
import csv, os, sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROB = os.path.join(ROOT, 'src/content/problems/L5/P03-particle-settling')
DATA, FIG = os.path.join(PROB, 'data'), os.path.join(PROB, 'fig')
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2412'
RUN = os.path.join(ROOT, 'cases/L5-P03/runs', TAG)
# ESI tracks the parcel one step ahead of the written time, Foundation (particles function object) one step behind
# (checked against the exact analytical-scheme solution): the release offset is +dt (ESI) or -dt (Foundation)
SHIFT = -1 if TAG.startswith('foundation') else 1
WHAT = 'foamRun -solver functions + particles function object (OpenFOAM Foundation v13)' if TAG.startswith('foundation') else 'icoUncoupledKinematicParcelFoam (OpenFOAM ESI v2412)'
D, RP, RF, MU, G = 1e-5, 2500.0, 1000.0, 1e-3, 9.81
TAU = RP * D * D / (18 * MU); VT = (1 - RF / RP) * G * TAU


def stokes(t):
    return VT * (1 - np.exp(-t / TAU))


def sphere_drag_rhs(t, v):
    re = RF * abs(v[0]) * D / MU
    return [(1 - RF / RP) * G - v[0] / TAU * (1 + re ** (2 / 3) / 6)]


def sphere_drag_terminal():
    return brentq(lambda v: (1 - RF / RP) * G - v / TAU * (1 + (RF * v * D / MU) ** (2 / 3) / 6), 0.5 * VT, VT)


def t63(t, v, vinf):
    k = np.where(v >= (1 - np.exp(-1)) * vinf)[0][0]
    return t[k - 1] + ((1 - np.exp(-1)) * vinf - v[k - 1]) * (t[k] - t[k - 1]) / (v[k] - v[k - 1])


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
    vsd = sphere_drag_terminal()
    tt = np.linspace(0, 1e-4, 4001)
    sd = solve_ivp(sphere_drag_rhs, (0, 1e-4), [0.0], t_eval=tt, rtol=1e-12, atol=1e-16).y[0]
    with open(os.path.join(DATA, 'exact_values.csv'), 'w') as fh:
        fh.write('# One sphere released from rest: d = 10 um, rho_p = 2500, water rho = 1000, mu = 1e-3, g = 9.81; tools/plot_l5p03.py\n')
        fh.write('quantity,value,meaning\n')
        fh.write(f'tau_s,{TAU:.6e},Stokes relaxation time rho_p d^2/(18 mu)\n')
        fh.write(f'v_terminal_m_s,{VT:.6e},Stokes terminal velocity (1 - rho/rho_p) g tau\n')
        fh.write(f'Re_terminal,{RF * VT * D / MU:.3e},particle Reynolds number at terminal velocity\n')
        fh.write(f'v_terminal_sphereDrag_m_s,{vsd:.6e},terminal velocity with Cd = 24/Re (1 + Re^(2/3)/6) (the drag law in the OpenFOAM case)\n')
        fh.write(f't63_sphereDrag_s,{t63(tt, sd, vsd):.6e},time to 63.2 % of terminal velocity with that drag law\n')
    rows = []; R = {}
    for s in ('analytical', 'Euler'):
        for us in (1, 2, 5, 10, 20):
            raw = np.genfromtxt(os.path.join(RUN, f'{s}_dt{us}.csv'), delimiter=',', names=True)
            # the parcel is tracked one step more than the written time suggests (checked: v(t_n) = exact(t_n + dt) for the
            # analytical scheme, also with SOI > 0), so its effective release is at t = -dt: shift by dt, drop the t = 0 row
            a = dict(t=np.concatenate(([0.0], raw['t'][1:] + SHIFT * us * 1e-6)), v=np.concatenate(([0.0], raw['v'][1:])), t_raw=raw['t'], v_raw=raw['v'])
            R[(s, us)] = a
            rows.append(dict(scheme=s, dt_us=us, dt_over_tau=f'{us * 1e-6 / TAU:.3f}', v_end=f"{a['v'][-1]:.6e}",
                             v_end_vs_stokes_vt_pct=f"{100 * (a['v'][-1] / VT - 1):.3f}",
                             t63_raw_us=f"{1e6 * t63(a['t_raw'], a['v_raw'], vsd):.3f}",
                             t63_shifted_us=f"{1e6 * t63(a['t'], a['v'], vsd):.3f}"))
    with open(os.path.join(DATA, f'run_{TAG}.csv'), 'w', newline='') as fh:
        fh.write(f'# {WHAT}, sphereDrag + gravity; v_end = last value (t = 100 us written; 7.2-7.3 tau); t63 = time to 63.2 % of the sphereDrag terminal velocity, from the written times (raw) and with the one-step release offset removed (shifted)\n')
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(r)
    print('tau', TAU, 'vt', VT, 'vt sphereDrag', vsd, 't63 sD', t63(tt, sd, vsd))
    fig, ax = plt.subplots(figsize=(6.6, 4))
    ax.plot(tt / TAU, stokes(tt) / VT, color=INK, lw=1.4, label='exact (Stokes)')
    for (s, us), col, mk in ((('analytical', 1), BLUE, 'o'), (('Euler', 1), NAVY, 's'), (('Euler', 10), ORANGE, '^'), (('Euler', 20), '#c0392b', 'v')):
        a = R[(s, us)]; ax.plot(a['t'] / TAU, a['v'] / VT, ls='none', marker=mk, ms=4, color=col, label=f'{s}, Δt = {us} µs (Δt/τ = {us * 1e-6 / TAU:.2f})')
    ax.set_xlabel('t / τ  (run times shifted by one step, see text)'); ax.set_ylabel('v / v_t'); ax.set_xlim(0, 7.2); ax.legend(frameon=False, fontsize=8, loc='lower right')
    fig.savefig(os.path.join(FIG, 'l5p03-velocity.svg'), format='svg', bbox_inches='tight', metadata={'Date': None}); plt.close(fig)
    print('wrote figure')


if __name__ == '__main__':
    main()
