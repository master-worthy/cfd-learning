#!/usr/bin/env python3
"""Exact Stokes flow between eccentric cylinders (Wannier 1950, Q. Appl. Math. 8, 1-32), inner cylinder rotating.
Formulas transcribed from the Basilisk test src/test/wannier.c (http://basilisk.fr/src/test/wannier.c, opened 2026-12-11).
Coordinates of psiuv: outer cylinder radius r2 centred at the origin, inner radius r1 centred at (0, -e) (checked: the
field gives u_theta = v1, u_r = 0 on the inner wall and u = 0 on the outer wall); v1, v2 are the tangential wall speeds,
counter-clockwise positive. The torque on the inner cylinder per metre (mu = 1) is computed here by integrating the wall
shear stress of the exact field (one-sided finite difference on the analytic velocity); pressure gives no torque.
Usage: python3 tools/wannier_exact.py <r1> <r2> <e> [v1]
"""
import math, sys

def psiuv(x, y, r1, r2, e, v1, v2):
    d1 = (r2*r2 - r1*r1)/(2.*e) - e/2.; d2 = d1 + e
    s = math.sqrt((r2 - r1 - e)*(r2 - r1 + e)*(r2 + r1 + e)*(r2 + r1 - e))/(2.*e)
    l1 = math.log((d1 + s)/(d1 - s)); l2 = math.log((d2 + s)/(d2 - s))
    den = (r2*r2 + r1*r1)*(l1 - l2) - 4.*s*e
    curlb = 2.*(d2*d2 - d1*d1)*(r1*v1 + r2*v2)/((r2*r2 + r1*r1)*den) + r1*r1*r2*r2*(v1/r1 - v2/r2)/(s*(r1*r1 + r2*r2)*(d2 - d1))
    A = -0.5*(d1*d2 - s*s)*curlb; B = (d1 + s)*(d2 + s)*curlb; C = (d1 - s)*(d2 - s)*curlb
    D = (d1*l2 - d2*l1)*(r1*v1 + r2*v2)/den - 2.*s*((r2*r2 - r1*r1)/(r2*r2 + r1*r1))*(r1*v1 + r2*v2)/den - r1*r1*r2*r2*(v1/r1 - v2/r2)/((r1*r1 + r2*r2)*e)
    E = 0.5*(l1 - l2)*(r1*v1 + r2*v2)/den; F = e*(r1*v1 + r2*v2)/den
    y += d2; spy = s + y; smy = s - y; zp = x*x + spy*spy; zm = x*x + smy*smy
    l = math.log(zp/zm); zr = 2.*(spy/zp + smy/zm)
    ux = -A*zr - B*((s + 2.*y)*zp - 2.*spy*spy*y)/(zp*zp) - C*((s - 2.*y)*zm + 2.*smy*smy*y)/(zm*zm) - D - E*2.*y - F*(l + y*zr)
    uy = -A*8.*s*x*y/(zp*zm) - B*2.*x*y*spy/(zp*zp) - C*2.*x*y*smy/(zm*zm) + E*2.*x - F*8.*s*x*y*y/(zp*zm)
    return ux, uy

def inner_torque(r1, r2, e, v1=1.0, n=4000, h=None):
    """Torque about the inner centre, mu = 1, per metre: integral of r1 tau_r_theta, tau_r_theta = mu r d(u_theta/r)/dr."""
    h = h or r1 * 1e-5; T = 0.0
    for k in range(n):
        th = 2 * math.pi * (k + 0.5) / n; c, s_ = math.cos(th), math.sin(th)
        def w(r):
            ux, uy = psiuv(r*c, -e + r*s_, r1, r2, e, v1, 0.0); return (-ux*s_ + uy*c) / r
        g = (-3 * w(r1) + 4 * w(r1 + h) - w(r1 + 2*h)) / (2 * h)
        T += r1 * (r1 * g) * r1 * 2 * math.pi / n
    return T

if __name__ == '__main__':
    r1, r2, e = map(float, sys.argv[1:4]); v1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    T = inner_torque(r1, r2, e, v1)
    Tc = -4 * math.pi * (v1 / r1) * r1**2 * r2**2 / (r2**2 - r1**2)
    print(f'torque on the inner cylinder (mu = 1, per metre): {T:.6f}; concentric value {Tc:.6f}; ratio {T/Tc:.5f}')
