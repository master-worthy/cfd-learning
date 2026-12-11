#!/usr/bin/env python3
"""L9-P01 converging-diverging nozzle: exact quasi-one-dimensional solution (isentropic flow, normal shock).
Nozzle half-height h(x) = ht (1 + 2 (x - 0.5)^2), 0 <= x <= 1, so A/A* = 1 + 2 (x - 0.5)^2 (planar, per unit depth).
Units: p0 = 1, T0 = 1, R = 1, gamma = 1.4 (rho0 = 1, c0 = sqrt(1.4)).
Writes data/exact_values.csv and data/exact_profiles.csv (Mach and p/p0 along x for both cases).
Usage: python3 tools/l9p01_exact.py [outdir]"""
import sys, os, math, csv
def brentq(f, a, b):   # bisection to round-off (no SciPy needed)
    fa = f(a)
    for _ in range(200):
        m = 0.5 * (a + b); fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return 0.5 * (a + b)
g = 1.4; ht = 0.1; XS = 0.75          # design shock position for case B
def AR(x): return 1 + 2 * (x - 0.5) ** 2
def area_mach(M): return (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1)))
def mach(ar, sup): return brentq(lambda M: area_mach(M) - ar, 1 + 1e-12, 50) if sup else brentq(lambda M: area_mach(M) - ar, 1e-9, 1 - 1e-12)
def p_ratio(M): return (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))
def shock_M2(M1): return math.sqrt((1 + (g - 1) / 2 * M1 ** 2) / (g * M1 ** 2 - (g - 1) / 2))
def p0_ratio(M1):  # p02/p01 across a normal shock
    a = ((g + 1) / 2 * M1 ** 2 / (1 + (g - 1) / 2 * M1 ** 2)) ** (g / (g - 1))
    b = (2 * g / (g + 1) * M1 ** 2 - (g - 1) / (g + 1)) ** (-1 / (g - 1))
    return a * b
# choked mass flow through the full nozzle (both halves), per unit depth: rho* c* A*
mdot_full = (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1))) * math.sqrt(g) * 2 * ht
# case A: fully supersonic exit
Me_A = mach(AR(1.0), True); pe_A = p_ratio(Me_A)
# case B: shock at XS
M1 = mach(AR(XS), True); M2 = shock_M2(M1); r0 = p0_ratio(M1)
Astar2 = 1 / r0                        # A*2/A*1 = p01/p02
Me_B = mach(AR(1.0) * r0, False)      # A_e/A*2 = (A_e/A*1)(p02/p01)
pe_B = r0 * p_ratio(Me_B)
def M_of(x, case):
    if x < 0.5: return mach(AR(x), False)
    if x == 0.5: return 1.0
    if case == 'A' or x < XS: return mach(AR(x), True)
    return mach(AR(x) * r0, False)
def p_of(x, case):
    M = M_of(x, case); return p_ratio(M) * (r0 if (case == 'B' and x >= XS) else 1)
out = sys.argv[1] if len(sys.argv) > 1 else 'src/content/problems/L9/P01-cd-nozzle/data'
os.makedirs(out, exist_ok=True)
vals = [('mdot', 'Choked mass flow of the full nozzle per unit depth', mdot_full), ('mdot_param', 'Mass-flow parameter mdot sqrt(R T0) / (p0 A*)', mdot_full / (2 * ht)),
        ('Me_A', 'Case A exit Mach number', Me_A), ('pe_A', 'Case A exit pressure p_e/p0', pe_A),
        ('M1_B', 'Case B Mach number ahead of the shock', M1), ('M2_B', 'Case B Mach number behind the shock', M2),
        ('p0ratio_B', 'Case B total-pressure ratio p02/p01', r0), ('Me_B', 'Case B exit Mach number', Me_B),
        ('pb_B', 'Case B back pressure p_b/p0 that puts the shock at x = 0.75', pe_B), ('xs_B', 'Case B shock position x_s', XS)]
with open(os.path.join(out, 'exact_values.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'quantity', 'value'])
    for k, q, v in vals: w.writerow([k, q, f'{v:.6f}'])
with open(os.path.join(out, 'exact_profiles.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['x', 'A_over_Astar', 'M_A', 'p_A', 'M_B', 'p_B'])
    for i in range(201):
        x = i / 200
        if abs(x - XS) < 1e-12:   # write both sides of the shock
            w.writerow([f'{x:.4f}', f'{AR(x):.6f}', f'{M_of(x,"A"):.6f}', f'{p_of(x,"A"):.6f}', f'{M1:.6f}', f'{p_ratio(M1):.6f}'])
        w.writerow([f'{x:.4f}', f'{AR(x):.6f}', f'{M_of(x,"A"):.6f}', f'{p_of(x,"A"):.6f}', f'{M_of(x,"B"):.6f}', f'{p_of(x,"B"):.6f}'])
for k, q, v in vals: print(f'{k:10s} {v:.6f}  {q}')
