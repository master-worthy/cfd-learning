#!/usr/bin/env python3
"""L3-P01 reference values: fully developed laminar Nusselt numbers in a circular pipe, derived here (no table copied).

Velocity u = 2 Ub (1 - r^2) (r scaled by R). Temperature far downstream:
  constant wall heat flux (H): T = c x + theta(r)  ->  Nu_D = 48/11 exactly (closed form, see the Solution tab);
  constant wall temperature (T): T - Tw = theta(r) exp(-beta x)  ->  eigenvalue problem
      theta'' + theta'/r + (2 beta Pe_R (1 - r^2) + beta^2) theta = 0,  theta'(0) = 0, theta(1) = 0,  Pe_R = Ub R / alpha,
  solved by shooting; Nu_D = 2 |theta'(1)| / |theta_b| with the bulk (mixing-cup) theta_b. The beta^2 term is axial conduction.
Writes <problem>/data/reference_nu_laminar.csv. Usage (repository root): python tools/l3p01_graetz.py   (needs scipy)
"""
import os
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'src/content/problems/L3/P01-heated-pipe/data/reference_nu_laminar.csv')


def shoot(beta, PeR):
    f = lambda r, y: [y[1], -y[1] / r - (beta * PeR * 2 * (1 - r**2) + beta**2) * y[0], 2 * (1 - r**2) * y[0] * r, 2 * (1 - r**2) * r]
    return solve_ivp(f, (1e-9, 1), [1, 0, 0, 0], rtol=1e-12, atol=1e-14)


def nu_t(PeD):
    PeR = PeD / 2
    bs = np.linspace(1, 6, 60) / PeR
    v = [shoot(b, PeR).y[0, -1] for b in bs]
    i = next(k for k in range(1, len(v)) if v[k - 1] * v[k] < 0)
    b = brentq(lambda x: shoot(x, PeR).y[0, -1], bs[i - 1], bs[i], xtol=1e-18)
    s = shoot(b, PeR)
    return 2 * abs(s.y[1, -1]) / abs(s.y[2, -1] / s.y[3, -1]), b * PeR


if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as fh:
        fh.write('# Fully developed laminar Nu_D in a circular pipe, derived by tools/l3p01_graetz.py (H: closed form 48/11; T: eigenvalue problem by shooting)\n')
        fh.write('boundary_condition,Pe_D,Nu_D\n')
        fh.write(f'constant heat flux,any,{48 / 11:.6f}\n')
        for pe in (1e12, 1000, 200, 100):
            nu, _ = nu_t(pe); fh.write(f"constant wall temperature,{'no axial conduction' if pe > 1e9 else int(pe)},{nu:.6f}\n")
            print(pe, nu)
    print('wrote', os.path.relpath(OUT, ROOT))
