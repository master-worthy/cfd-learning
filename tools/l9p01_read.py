#!/usr/bin/env python3
"""Read a finished L9-P01 nozzle run (latest time) and write centreline.csv (x, p/p0, Mach) and summary values.
Uses the time-averaged fields (pMean, TMean, UMean) when present.
Usage: l9p01_read.py <run_dir> <out_dir>  -> prints one CSV line: mdot_full, mdot_imbalance_pct, Me, pe, x_shock"""
import os, re, sys, glob, math
g = 1.4
d, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
txt = open(f'{d}/system/blockMeshDict').read()
nx = int(re.search(r'^nx (\d+);', txt, re.M).group(1)); ny = int(re.search(r'^ny (\d+);', txt, re.M).group(1))
t = max((x for x in os.listdir(d) if re.fullmatch(r'[0-9.e+-]+', x) and x != '0'), key=float)
def field(name, vec=False):
    s = open(f'{d}/{t}/{name}').read()
    m = re.search(r'internalField\s+nonuniform\s+List<\w+>\s*(\d+)\s*\((.*?)\n\)\s*;', s, re.S)
    if vec: return [tuple(map(float, v.split())) for v in re.findall(r'\(([^()]+)\)', m.group(2))]
    return list(map(float, m.group(2).split()))
avg = os.path.exists(f'{d}/{t}/pMean')     # time-averaged fields from the fieldAverage function object
p, T, U, C = field('pMean' if avg else 'p'), field('TMean' if avg else 'T'), field('UMean' if avg else 'U', True), field('C', True)
t0 = float(re.search(r'timeStart\s+([0-9.]+);', open(f'{d}/system/controlDict').read()).group(1)) if avg else 0.0
M = [math.hypot(u[0], u[1]) / math.sqrt(g * Tk) for u, Tk in zip(U, T)]
with open(f'{out}/centreline.csv', 'w') as f:
    f.write('x,p,M\n')
    for i in range(nx): f.write(f'{C[i][0]:.6f},{p[i]:.6f},{M[i]:.6f}\n')
# exit column: cells i = nx-1, averaged over the column (uniform spacing in y)
col = [j * nx + nx - 1 for j in range(ny)]
pe = sum(p[k] for k in col) / ny; Me = sum(M[k] for k in col) / ny
def last(name):   # mean over t >= timeStart of the mass-flow history (the last value if not averaged)
    rows = [l.split() for l in open(glob.glob(f'{d}/postProcessing/{name}/*/surfaceFieldValue.dat')[0]) if l.strip() and not l.startswith('#')]
    v = [float(r[1]) for r in rows if float(r[0]) >= t0] if avg else [float(rows[-1][1])]
    return sum(v) / len(v)
mi, mo = -last('inletFlow'), last('outletFlow')
mdot = 2 * mo / 0.01
# shock: first centreline crossing (x > 0.5) of the mid pressure between the exact pre- and post-shock values
xs = float('nan'); pmid = 0.5 * (0.306367 + 0.667600)   # exact p1/p0 and p2/p0 at the design shock (l9p01_exact.py)
for i in range(nx // 2, nx - 1):
    if p[i] < pmid <= p[i + 1]:
        xs = C[i][0] + (pmid - p[i]) / (p[i + 1] - p[i]) * (C[i + 1][0] - C[i][0]); break
print(f'{mdot:.6f},{100*(mo-mi)/mi:.4f},{Me:.6f},{pe:.6f},{xs:.5f},{t}')
