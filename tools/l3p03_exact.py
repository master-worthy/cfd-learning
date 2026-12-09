#!/usr/bin/env python3
"""L3-P03 exact relations: balanced counterflow exchanger of two plug-flow channels (slip walls) separated by a solid wall.
Fully developed (middle) region: T = a*x + f(y) in all three layers with the same slope a, so the wall flux q is uniform.
A plug-flow channel of height H heated on one side with the other side adiabatic has conduction-only profile
f(y) quadratic, and (T_bulk - T_wall) = q*H/(3k)  ->  R_fluid = H/(3k) per channel (exact).
1/U = 2H/(3k) + t/k_w.  Interface temperature (fluid A side): theta = (T_iA - T_bB)/(T_bA - T_bB) = 1 - U*H/(3k).
Balanced counterflow (C_A = C_B = C = rho*cp*u*H per unit depth): eps = NTU/(1+NTU), NTU = U*L/C (ideal, no entrance effects).
Usage: python tools/l3p03_exact.py
"""
H, t, k, kw = 0.01, 0.002, 0.6, 15.0
rho, cp, u, L = 1000.0, 4000.0, 0.001, 1.0

R_fluid = H / (3 * k)
U = 1.0 / (2 * R_fluid + t / kw)
C = rho * cp * u * H
NTU = U * L / C
eps = NTU / (1 + NTU)
theta = 1 - U * R_fluid
if __name__ == '__main__':
    print(f'R_fluid = {R_fluid:.6e} m2K/W per channel; R_wall = {t/kw:.6e}')
    print(f'U = {U:.6f} W/m2K')
    print(f'C = {C:.3f} W/(m K) per unit depth; NTU = {NTU:.6f}; eps (ideal) = {eps:.6f}')
    print(f'theta_iA = {theta:.6f}; Pe = uH/alpha = {u*H*rho*cp/k:.1f}')
