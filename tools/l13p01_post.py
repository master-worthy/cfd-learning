#!/usr/bin/env python3
"""L13-P01: sloshing period and decay from the interface height next to the left wall.
Reads postProcessing/surfaceHeight/0/height.dat (columns: t, hB and hL at the wall, hB and hL at mid-tank).
Period: mean spacing of the zero up- and down-crossings of eta = h - 0.5 over the whole record.
Decay: logarithmic decrement from successive crest heights. Prints: period_s, n_half_periods, first_crest, last_crest, log_decrement
Usage: l13p01_post.py <height.dat> [eta_out.csv]"""
import sys, math
rows = [l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
t = [float(r[0]) for r in rows]; e = [float(r[1]) - 0.5 for r in rows]
cr = []
for i in range(1, len(e)):
    if (e[i - 1] > 0) != (e[i] > 0):
        cr.append(t[i - 1] + e[i - 1] / (e[i - 1] - e[i]) * (t[i] - t[i - 1]))
half = [b - a for a, b in zip(cr, cr[1:])]
period = 2 * (cr[-1] - cr[0]) / (len(cr) - 1)
crests = []    # largest |eta| between successive crossings (the wall elevation at each half period)
bounds = [0.0] + cr + [t[-1]]
for a, b in zip(bounds, bounds[1:]):
    seg = [abs(v) for tt, v in zip(t, e) if a <= tt <= b]
    if seg and b < t[-1]: crests.append(max(seg))
ld = math.log(crests[0] / crests[-1]) / ((len(crests) - 1) / 2) if len(crests) > 2 else float('nan')
print(f'{period:.5f},{len(cr) - 1},{crests[0]:.5f},{crests[-1]:.5f},{ld:.5f}')
if len(sys.argv) > 2:
    with open(sys.argv[2], 'w') as f:
        f.write('t,eta_wall\n')
        for k in range(0, len(t), max(1, len(t) // 1500)): f.write(f'{t[k]:.5f},{e[k]:.6f}\n')
