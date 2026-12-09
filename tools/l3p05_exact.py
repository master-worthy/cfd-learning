#!/usr/bin/env python3
"""L3-P05 exact values: 2D square enclosure (side W = H = 1 m, infinitely long), black walls, transparent medium.
Bottom wall at T_h = 1000 K, the other walls at T_c = 300 K.
For black walls the radiosity of each wall is its emissive power sigma T^4, so the net flux absorbed at a point of a cold
wall is q = sigma (T_h^4 - T_c^4) F(point -> hot wall), with the 2D view factor from a differential strip to a finite strip
F = (sin(phi_2) - sin(phi_1)) / 2 (angles from the strip's normal; crossed-string result in the limit).
  top wall (y = H), point x:  F = [x / sqrt(x^2 + H^2) + (W - x) / sqrt((W - x)^2 + H^2)] / 2
  left wall (x = 0), point y: F = [1 - y / sqrt(W^2 + y^2)] / 2
Totals per metre of depth (crossed strings): opposite wall F = sqrt(2) - 1, each side wall F = (2 - sqrt(2)) / 2.
Usage: python tools/l3p05_exact.py [out.csv]
"""
import math, sys

SIGMA = 5.670374419e-8            # W m-2 K-4 (CODATA 2018, exact by the 2019 SI definition of the kelvin)
TH, TC, W, H = 1000.0, 300.0, 1.0, 1.0
DQ = SIGMA * (TH ** 4 - TC ** 4)


def f_top(x):
    return 0.5 * (x / math.hypot(x, H) + (W - x) / math.hypot(W - x, H))


def f_side(y):
    return 0.5 * (1 - y / math.hypot(W, y))


def values():
    return {
        'sigma_dT4_Wm2': DQ,
        'F_top_total': math.sqrt(2) - 1,
        'F_side_total': (2 - math.sqrt(2)) / 2,
        'Q_hot_Wm': -DQ * W,                                  # net emitted by the hot wall (negative = leaves the wall)
        'Q_top_Wm': DQ * (math.sqrt(2) - 1) * W,
        'Q_side_Wm': DQ * (2 - math.sqrt(2)) / 2 * W,
        'q_top_mid_Wm2': DQ * f_top(0.5),
        'q_top_corner_Wm2': DQ * f_top(0.0),
        'q_side_y05_Wm2': DQ * f_side(0.5),
    }


if __name__ == '__main__':
    v = values()
    for k, x in v.items(): print(f'{k:20s} {x:.6f}')
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'w') as fh:
            fh.write('# Exact values, black square enclosure, T_h = 1000 K (bottom), T_c = 300 K; per metre of depth; tools/l3p05_exact.py\n')
            fh.write('quantity,value,unit\n')
            for k, x in v.items():
                u = k.rsplit('_', 1)[1] if k.endswith(('Wm2', 'Wm')) else '-'
                fh.write(f"{k.rsplit('_', 1)[0] if u != '-' else k},{x:.6f},{ {'Wm2': 'W/m2', 'Wm': 'W/m', '-': '-'}[u] }\n")
