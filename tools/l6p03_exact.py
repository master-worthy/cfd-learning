#!/usr/bin/env python3
"""L6-P03 exact laminar plane jet (Bickley) carrying passive scalars: similarity solution of the boundary-layer equations.
Kinematic momentum flux per unit depth K = int u^2 dy (whole jet), scalar flux Q = int u c dy, virtual origin at x = 0:
  stream function psi = A x^(1/3) tanh(eta),  eta = B y / x^(2/3),  B = (K/(48 nu^2))^(1/3),  A B = (3K^2/(32 nu))^(1/3)
  u = A B x^(-1/3) sech^2(eta),   v = -d psi/dx = (A/3) x^(-2/3) [2 eta sech^2(eta) - tanh(eta)]
  c = c0 x^(-1/3) sech^(2 Sc)(eta),  c0 = Q / (A I(2 + 2 Sc)),  I(m) = int sech^m = sqrt(pi) Gamma(m/2) / Gamma((m+1)/2)
Checked symbolically: python tools/l6p03_exact.py --verify (needs sympy).
The case starts the jet from this exact solution at x = 10 (inlet plane) and runs to x = 70; downstream the solution
should stay on it. K = Q = 1, nu = 0.01.
Usage: python tools/l6p03_exact.py [--verify]
"""
import math, sys

K, Q, nu = 1.0, 1.0, 0.01
X_IN, X_OUT, Y_TOP = 10.0, 70.0, 20.0
SCS = (1.0, 2.0)
B = (K / (48 * nu**2))**(1 / 3)
A = (3 * K**2 / (32 * nu))**(1 / 3) / B


def I(m):
    return math.sqrt(math.pi) * math.gamma(m / 2) / math.gamma((m + 1) / 2)


def u(x, y):
    e = B * y / x**(2 / 3); return A * B * x**(-1 / 3) / math.cosh(e)**2


def v(x, y):
    e = B * y / x**(2 / 3); return A / 3 * x**(-2 / 3) * (2 * e / math.cosh(e)**2 - math.tanh(e))


def c(x, y, Sc):
    e = B * y / x**(2 / 3); return Q / (A * I(2 + 2 * Sc)) * x**(-1 / 3) / math.cosh(e)**(2 * Sc)


def u_c(x): return u(x, 0.0)
def c_c(x, Sc): return c(x, 0.0, Sc)
def half_u(x): return math.acosh(math.sqrt(2)) * x**(2 / 3) / B
def half_c(x, Sc): return math.acosh(2**(1 / (2 * Sc))) * x**(2 / 3) / B


def verify():
    import sympy as sp
    x, y, Kk, n, Sc = sp.symbols('x y K nu Sc', positive=True)
    Bs = (Kk / (48 * n**2))**sp.Rational(1, 3); As = (3 * Kk**2 / (32 * n))**sp.Rational(1, 3) / Bs
    e = Bs * y / x**sp.Rational(2, 3); psi = As * x**sp.Rational(1, 3) * sp.tanh(e)
    uu, vv = sp.diff(psi, y), -sp.diff(psi, x)
    cc = x**sp.Rational(-1, 3) * sp.cosh(e)**(-2 * Sc)
    res = [uu * sp.diff(uu, x) + vv * sp.diff(uu, y) - n * sp.diff(uu, y, 2),
           uu * sp.diff(cc, x) + vv * sp.diff(cc, y) - n / Sc * sp.diff(cc, y, 2)]
    f = [sp.lambdify((x, y, Kk, n, Sc), r) for r in res]
    for vals in [(10., 0.7, 1., 0.01, 1.), (30., 2., 1., 0.01, 2.), (7., 0.3, 1.3, 0.02, 0.7)]:
        print('residuals (momentum, scalar):', [float(g(*vals)) for g in f])
    # momentum and scalar fluxes by quadrature
    import numpy as np
    ys = np.linspace(-60, 60, 200001); dy = ys[1] - ys[0]
    print('K check', sum(u(30, t)**2 for t in ys[::50]) * dy * 50, 'Q check Sc=2', sum(u(30, t) * c(30, t, 2) for t in ys[::50]) * dy * 50)


if __name__ == '__main__':
    print(f'A = {A:.6f}, B = {B:.6f}')
    for xx in (X_IN, 40.0, X_OUT):
        print(f'x = {xx:g}: u_c = {u_c(xx):.6f}, c_c(Sc=1) = {c_c(xx, 1):.6f}, c_c(Sc=2) = {c_c(xx, 2):.6f}, '
              f'y_half u = {half_u(xx):.5f}, c(Sc=2) = {half_c(xx, 2):.5f}, Re_local = {u_c(xx) * half_u(xx) / nu:.1f}')
    if '--verify' in sys.argv: verify()
