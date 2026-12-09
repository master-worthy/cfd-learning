#!/usr/bin/env python3
"""Exact oblique-shock solution for a wedge (ramp) in supersonic flow, ideal gas (written for L4-P03).

The theta-beta-M relation  tan(theta) = 2 cot(beta) (M1^2 sin^2 beta - 1) / (M1^2 (gamma + cos 2 beta) + 2)
is solved for the weak-shock angle beta by bisection between the Mach angle and the angle of maximum deflection.
Then the normal-shock relations with Mn1 = M1 sin(beta) give the pressure, density and temperature ratios and M2.
Usage (repository root): python tools/oblique_shock.py   -> writes the L4-P03 reference CSV
"""
import math, os

G = 1.4


def theta_of_beta(M, b, g=G):
    return math.atan(2 / math.tan(b) * (M * M * math.sin(b) ** 2 - 1) / (M * M * (g + math.cos(2 * b)) + 2))


def weak_beta(M, theta, g=G):
    mu = math.asin(1 / M)
    # angle of maximum deflection by golden-section search, then bisection on the weak branch
    lo, hi = mu, math.pi / 2
    for _ in range(200):
        a, b = lo + 0.382 * (hi - lo), lo + 0.618 * (hi - lo)
        if theta_of_beta(M, a, g) < theta_of_beta(M, b, g): lo = a
        else: hi = b
    bmax = 0.5 * (lo + hi)
    if theta > theta_of_beta(M, bmax, g): raise ValueError('detached shock')
    lo, hi = mu, bmax
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if theta_of_beta(M, m, g) < theta: lo = m
        else: hi = m
    return 0.5 * (lo + hi)


def oblique(M1, theta_deg, g=G):
    th = math.radians(theta_deg); b = weak_beta(M1, th, g); Mn1 = M1 * math.sin(b)
    p21 = 1 + 2 * g / (g + 1) * (Mn1 ** 2 - 1)
    r21 = (g + 1) * Mn1 ** 2 / ((g - 1) * Mn1 ** 2 + 2)
    Mn2 = math.sqrt((1 + (g - 1) / 2 * Mn1 ** 2) / (g * Mn1 ** 2 - (g - 1) / 2))
    M2 = Mn2 / math.sin(b - th)
    p0 = ((g + 1) / 2 * Mn1 ** 2 / (1 + (g - 1) / 2 * Mn1 ** 2)) ** (g / (g - 1)) * (1 / p21) ** (1 / (g - 1))
    return dict(beta_deg=math.degrees(b), p2_p1=p21, rho2_rho1=r21, T2_T1=p21 / r21, M2=M2, p02_p01=p0)


M1, THETA = 2.0, 10.0

if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, 'src/content/problems/L4/P03-supersonic-wedge/data/exact_values.csv')
    r = oblique(M1, THETA)
    with open(out, 'w') as fh:
        fh.write(f'# Exact weak oblique shock, M1 = {M1}, wedge half-angle (ramp angle) {THETA} deg, gamma = 1.4; tools/oblique_shock.py\n')
        fh.write('quantity,value,meaning\n')
        meaning = dict(beta_deg='shock angle from the free-stream direction (deg)', p2_p1='static pressure ratio across the shock',
                       rho2_rho1='density ratio', T2_T1='temperature ratio', M2='Mach number behind the shock', p02_p01='total pressure ratio (loss)')
        for k in ('beta_deg', 'p2_p1', 'rho2_rho1', 'T2_T1', 'M2', 'p02_p01'):
            fh.write(f'{k},{r[k]:.6f},{meaning[k]}\n'); print(f'{k:10s} {r[k]:.6f}')
    # sanity check against the normal shock limit
    print('normal-shock check M=2 (theta->beta=90):', 1 + 2 * G / (G + 1) * (4 - 1))
