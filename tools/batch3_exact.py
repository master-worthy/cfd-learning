#!/usr/bin/env python3
"""Exact answers for L1-P05 (Stokes' first problem), L1-P06 (Stokes' second problem) and L3-P06 (slab conduction).
Writes src/content/problems/<L>/<P>/data/exact_values.csv and prints the values. Needs numpy and scipy.
  L1-P05: u/U0 = erfc(y / (2 sqrt(nu t)));  tau_w = mu U0 / sqrt(pi nu t)
  L1-P06: periodic state u/U0 = exp(-eta) sin(omega t - eta), eta = y / delta, delta = sqrt(2 nu / omega);
          tau_w = mu du/dy|0 = (mu U0 sqrt(2) / delta) sin(omega t - 3 pi/4)
  L3-P06: theta = (T - Ts)/(T0 - Ts) = sum 4(-1)^n / ((2n+1) pi) cos(l_n x / L) exp(-l_n^2 Fo), l_n = (2n+1) pi / 2
Usage (repository root): python3 tools/batch3_exact.py"""
import os, math
import numpy as np
from scipy.special import erfc
from scipy.optimize import brentq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def out(rel, rows):
    p = os.path.join(ROOT, 'src/content/problems', rel, 'data/exact_values.csv'); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f:
        f.write('key,value,unit,description\n')
        for r in rows: f.write(f'{r[0]},{r[1]:.6g},{r[2]},{r[3].replace(",", ";")}\n'); print(rel, r[0], f'{r[1]:.6g}', r[2])
# L1-P05
nu, U0, mu = 0.01, 1.0, 0.01
u = lambda y, t: U0 * erfc(y / (2 * math.sqrt(nu * t)))
d99 = 2 * brentq(lambda z: erfc(z) - 0.01, 0.5, 3)
out('L1/P05-impulsive-plate', [
    ('u_y0.1_t1', u(0.1, 1), 'm/s', 'velocity at y = 0.1 m, t = 1 s'),
    ('u_y0.2_t1', u(0.2, 1), 'm/s', 'velocity at y = 0.2 m, t = 1 s'),
    ('u_y0.1_t2', u(0.1, 2), 'm/s', 'velocity at y = 0.1 m, t = 2 s'),
    ('tau_w_t1', mu * U0 / math.sqrt(math.pi * nu * 1), 'Pa', 'wall shear stress at t = 1 s'),
    ('delta99_t1', d99 * math.sqrt(nu * 1), 'm', 'height where u = 0.01 U0 at t = 1 s'),
    ('delta99_coef', d99, '-', 'delta99 / sqrt(nu t)')])
# L1-P06
om = 2 * math.pi; ds = math.sqrt(2 * nu / om)
out('L1/P06-oscillating-plate', [
    ('delta_s', ds, 'm', 'penetration depth sqrt(2 nu / omega)'),
    ('amp_y0.1', math.exp(-0.1 / ds), '-', 'velocity amplitude / U0 at y = 0.1 m'),
    ('lag_y0.1_deg', math.degrees(0.1 / ds), 'deg', 'phase lag of u at y = 0.1 m behind the plate'),
    ('amp_y0.05', math.exp(-0.05 / ds), '-', 'velocity amplitude / U0 at y = 0.05 m'),
    ('tau_amp', mu * U0 * math.sqrt(2) / ds, 'Pa', 'wall shear stress amplitude'),
    ('tau_lag_deg', 135.0, 'deg', 'mu du/dy at the wall lags the plate velocity by 135 deg (the drag on the plate leads it by 45 deg)'),
    ('y_1pct', ds * math.log(100), 'm', 'height where the amplitude falls to 1 % of U0')])
# L3-P06
L, a, T0, Ts = 0.05, 1e-5, 300.0, 400.0
def theta(x, t, N=200):
    n = np.arange(N); l = (2 * n + 1) * math.pi / 2
    return float(np.sum(4 * (-1) ** n / ((2 * n + 1) * math.pi) * np.cos(l * x / L) * np.exp(-l ** 2 * a * t / L ** 2)))
Tc = lambda t: Ts + (T0 - Ts) * theta(0, t)
t390 = brentq(lambda t: Tc(t) - 390, 10, 5000)
out('L3/P06-slab-conduction', [
    ('Tc_50', Tc(50), 'K', 'centre temperature at t = 50 s'),
    ('Tc_100', Tc(100), 'K', 'centre temperature at t = 100 s'),
    ('Tc_250', Tc(250), 'K', 'centre temperature at t = 250 s'),
    ('T_quarter_100', Ts + (T0 - Ts) * theta(0.025, 100), 'K', 'temperature 25 mm from the face (x = L/2) at t = 100 s'),
    ('t_390', t390, 's', 'time for the centre to reach 390 K'),
    ('q_face_100', 16 * (T0 - Ts) / L * float(np.sum(-2 * np.exp(-((2*np.arange(200)+1)*math.pi/2)**2 * a * 100 / L**2))), 'W/m2', 'heat flux into the slab through one face at t = 100 s (k = 16)')])
