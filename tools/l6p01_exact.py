#!/usr/bin/env python3
"""L6-P01 exact solution: two streams (mass fraction 1 below y = H/2, 0 above) entering a channel in plug flow,
mixing by binary diffusion only; impermeable walls (zero flux at y = 0 and y = H).

Without axial diffusion (parabolic limit):  c = 1/2 + sum_n a_n cos(n pi y/H) exp(-k_n x),  a_n = 2 sin(n pi/2)/(n pi),
  k_n = (n pi/H)^2 D/U.
With axial diffusion (elliptic, semi-infinite channel), each Fourier mode decays with
  k_n = (-U + sqrt(U^2 + 4 D^2 (n pi/H)^2)) / (2 D)   (root of D k^2 + U k - D (n pi/H)^2 = 0).
Writes the L6-P01 reference CSV. Usage (repository root): python tools/l6p01_exact.py
"""
import math, os

H, U, D = 1.0, 1.0, 0.01        # Pe = U H / D = 100


def k(n, axial=True):
    q = n * math.pi / H
    return (-U + math.sqrt(U * U + 4 * D * D * q * q)) / (2 * D) if axial else q * q * D / U


def conc(x, y, axial=True, nmax=2001):
    s = 0.5
    for n in range(1, nmax, 2):                       # even n vanish (sin(n pi/2) = 0)
        s += 2 * math.sin(n * math.pi / 2) / (n * math.pi) * math.cos(n * math.pi * y / H) * math.exp(-k(n, axial) * x)
    return s


def mixing_length(tol=0.01, axial=True):
    lo, hi = 1.0, 500.0                               # wall value |c(x, 0) - 1/2| falls to tol
    for _ in range(100):
        m = 0.5 * (lo + hi)
        if conc(m, 0.0, axial) - 0.5 > tol: lo = m
        else: hi = m
    return 0.5 * (lo + hi)


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, 'src/content/problems/L6/P01-binary-diffusion/data/exact_values.csv')
    rows = []
    for x in (2, 5, 10, 20):
        rows.append((f'c_wall_x{x}', conc(x, 0.0), conc(x, 0.0, False), f'mass fraction at the lower wall at x = {x} H'))
    rows.append(('L_mix_1pct', mixing_length(), mixing_length(axial=False), 'x/H where the wall value is within 0.01 of the mixed value 0.5'))
    with open(out, 'w') as fh:
        fh.write('# Exact plug-flow mixing of two streams by diffusion, Pe = U H / D = 100; tools/l6p01_exact.py (Fourier series, 1000 modes)\n')
        fh.write('quantity,with_axial_diffusion,without_axial_diffusion,meaning\n')
        for q, a, b, m in rows:
            fh.write(f'{q},{a:.6f},{b:.6f},{m}\n'); print(f'{q:12s} {a:.6f} {b:.6f}')
