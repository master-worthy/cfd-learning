#!/usr/bin/env python3
"""L5-P04 exact steady state of a liquid-fluidised bed in the two-fluid (Eulerian) model with the Wen-Yu drag law.
Steady, uniform bed, particles at rest, superficial liquid velocity U0:
  sum of both momentum equations: dp/dz = -(alpha_d rho_d + alpha_c rho_c) g   (the liquid pressure carries the bed)
  particle equation: 0 = -alpha_d dp/dz - alpha_d rho_d g + K U0/alpha_c  ->  K U0/alpha_c = alpha_d alpha_c (rho_d - rho_c) g
Wen-Yu (as in Fluent and in OpenFOAM's twoPhaseEulerFoam WenYu.C):
  K = 0.75 alpha_d rho_c nu_c / d^2 * CdsRes * alpha_c^-2.65,  CdsRes = 24 (1 + 0.15 Res^0.687), Res = alpha_c |Ur| d / nu_c
With Ur = U0/alpha_c, Res = U0 d / nu_c does not depend on alpha_c, so
  alpha_c = [0.75 CdsRes mu_c U0 / ((rho_d - rho_c) g d^2)]^(1/4.65)          (closed form; Richardson-Zaki form with n = 4.65)
Bed pressure drop (no wall friction): dp_bed = (rho_d - rho_c) g V_s/A, whatever the drag law.
Usage: python tools/l5p04_exact.py
"""
rho_c, mu_c = 1000.0, 1.0e-3          # water
rho_d, d = 2500.0, 1.0e-3             # glass beads
g = 9.81
U0 = 0.04                             # superficial velocity (m/s)
Vs = 0.12                             # solid volume per unit bed area (m): packed bed 0.2 m at alpha_d 0.6

Re0 = rho_c * U0 * d / mu_c
CdsRes = 24 * (1 + 0.15 * Re0**0.687)
alpha_c = (0.75 * CdsRes * mu_c * U0 / ((rho_d - rho_c) * g * d * d))**(1 / 4.65)
alpha_d = 1 - alpha_c
H_bed = Vs / alpha_d
dp_bed = (rho_d - rho_c) * g * Vs
# single-particle terminal velocity with the same drag (alpha_c = 1): U0 at which alpha_c reaches 1
def _ut():
    lo, hi = 1e-4, 10.0
    f = lambda u: 0.75 * 24 * (1 + 0.15 * (rho_c * u * d / mu_c)**0.687) * mu_c * u / ((rho_d - rho_c) * g * d * d) - 1
    for _ in range(200):
        m = 0.5 * (lo + hi); lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return 0.5 * (lo + hi)
U_t = _ut()


def U_balance(ac):
    """Superficial liquid velocity (relative to the particles) that holds a uniform layer of liquid fraction ac."""
    lo, hi = 1e-7, 10.0
    f = lambda u: 0.75 * 24 * (1 + 0.15 * (rho_c * u * d / mu_c)**0.687) * mu_c * u / ((rho_d - rho_c) * g * d * d) - ac**4.65
    for _ in range(200):
        m = 0.5 * (lo + hi); lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return 0.5 * (lo + hi)


# Start-up from the packed bed (alpha_d0 = 0.6, height H0 = 0.2 m), kinematic (Kynch-type) solution:
# the packed layer is lifted as a plug moving at V_p = U0 - U_p0 (U_p0 = relative flux that just carries a layer at 0.6);
# a fluidised layer at alpha_d grows under it; its top (the plug's bottom) rises at s = alpha_d0 V_p / (alpha_d0 - alpha_d).
alpha_d0, H0 = 0.6, 0.2
U_p0 = U_balance(1 - alpha_d0)
V_plug = U0 - U_p0
s_front = alpha_d0 * V_plug / (alpha_d0 - alpha_d)
t_end = H0 / (s_front - V_plug)

if __name__ == '__main__':
    print(f'Re0 = {Re0:.3f}; CdsRes = {CdsRes:.6f}')
    print(f'alpha_c = {alpha_c:.6f}; alpha_d = {alpha_d:.6f}')
    print(f'H_bed = {H_bed:.6f} m; dp_bed = {dp_bed:.3f} Pa')
    print(f'U_t (Wen-Yu at alpha_c = 1) = {U_t:.6f} m/s')
    print(f'start-up: U_p0 = {U_p0:.6f} m/s; plug speed = {V_plug:.6f} m/s; front speed = {s_front:.6f} m/s; t_end = {t_end:.4f} s; H(t_end) = {H0 + V_plug * t_end:.6f} m')
