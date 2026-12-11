#!/usr/bin/env python3
"""Write 0/p, 0/T and 0/U internal fields from an exact quasi-1D solution, for an nx x ny blockMesh of this nozzle
(cells numbered x fastest). No argument: fully supersonic diverging part. With an argument xs: a normal shock at x = xs
and subsonic flow behind it. Usage: python3 init_fields.py [xs]   (reads nx, ny from system/blockMeshDict)"""
import re, math, sys
g = 1.4
XS = float(sys.argv[1]) if len(sys.argv) > 1 else None
txt = open('system/blockMeshDict').read()
nx = int(re.search(r'^nx (\d+);', txt, re.M).group(1)); ny = int(re.search(r'^ny (\d+);', txt, re.M).group(1))
def am(M): return (1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1)))
def mach(ar, sup):
    a, b = (1.0, 50.0) if sup else (1e-9, 1.0)
    for _ in range(100):
        m = 0.5 * (a + b)
        if (am(m) > ar) == sup: b = m
        else: a = m
    return 0.5 * (a + b)
AR = lambda x: 1 + 2 * (x - 0.5) ** 2
r0 = 1.0
if XS is not None:   # total-pressure ratio across the normal shock at XS
    M1 = mach(AR(XS), True)
    r0 = ((g + 1) / 2 * M1 ** 2 / (1 + (g - 1) / 2 * M1 ** 2)) ** (g / (g - 1)) * (2 * g / (g + 1) * M1 ** 2 - (g - 1) / (g + 1)) ** (-1 / (g - 1))
p, T, U = [], [], []
for i in range(nx):
    x = (i + 0.5) / nx
    if XS is not None and x > XS: M, p0 = mach(AR(x) * r0, False), r0
    else: M, p0 = mach(AR(x), x > 0.5), 1.0
    f = 1 + (g - 1) / 2 * M * M
    p.append(p0 * f ** (-g / (g - 1))); T.append(1 / f); U.append(M * math.sqrt(g / f))
def put(name, vals, vec=False):
    s = open('0/' + name).read()
    n = nx * ny
    body = '\n'.join((f'({vals[k % nx]:.8g} 0 0)' if vec else f'{vals[k % nx]:.8g}') for k in range(n))
    kind = 'List<vector>' if vec else 'List<scalar>'
    s = re.sub(r'internalField\s+uniform[^;]*;', f'internalField   nonuniform {kind}\n{n}\n(\n{body}\n);', s)
    open('0/' + name, 'w').write(s)
put('p', p); put('T', T); put('U', U, True)
