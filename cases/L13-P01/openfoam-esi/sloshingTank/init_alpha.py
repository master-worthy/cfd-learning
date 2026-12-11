#!/usr/bin/env python3
"""Write the initial water volume fraction 0/alpha.water for the surface eta(x) = h + a cos(pi x / L)
on the uniform nx x ny blockMesh of this tank (cells numbered x fastest). Each cell's fraction is the exact
area below the surface, from 50 sub-columns per cell. Usage: python3 init_alpha.py"""
import re, math
L, H, h, a = 1.0, 0.8, 0.5, 0.02
txt = open('system/blockMeshDict').read()
nx = int(re.search(r'^nx (\d+);', txt, re.M).group(1)); ny = int(re.search(r'^ny (\d+);', txt, re.M).group(1))
dx, dy = L / nx, H / ny
vals = []
for j in range(ny):
    y0 = j * dy
    for i in range(nx):
        s = 0.0
        for k in range(50):
            x = (i + (k + 0.5) / 50) * dx
            s += min(max((h + a * math.cos(math.pi * x / L) - y0) / dy, 0.0), 1.0)
        vals.append(s / 50)
s = open('0/alpha.water').read()
body = '\n'.join(f'{v:.8g}' for v in vals)
s = re.sub(r'internalField\s+uniform[^;]*;', f'internalField   nonuniform List<scalar>\n{len(vals)}\n(\n{body}\n);', s)
open('0/alpha.water', 'w').write(s)
