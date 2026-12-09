#!/usr/bin/env python3
"""L5-P02 Foundation: write 0/alpha.bubble (area fraction of the circle r = 0.25 at (0.5, 0.5) in each cell, 20 x 20
sub-samples) for the uniform blockMesh grid of the case (domain 1 x 2, cells numbered x fastest).
Usage: python3 tools/l5p02_foundation_init.py <case>
"""
import os, re, sys
import numpy as np
case = sys.argv[1]
nx, ny = map(int, re.search(r'\((\d+) (\d+) 1\)', open(os.path.join(case, 'system/blockMeshDict')).read()).groups())
dx, dy, k = 1.0 / nx, 2.0 / ny, 20
s = (np.arange(k) + 0.5) / k
xc, yc = (np.arange(nx) + 0.5) * dx, (np.arange(ny) + 0.5) * dy
fx = ((np.arange(nx)[:, None] + s[None, :]) * dx - 0.5) ** 2          # nx x k
fy = ((np.arange(ny)[:, None] + s[None, :]) * dy - 0.5) ** 2          # ny x k
alpha = np.empty((ny, nx))
for j in range(ny):
    alpha[j] = ((fx[:, :, None] + fy[j][None, None, :]) <= 0.0625).mean(axis=(1, 2))
tmpl = open(os.path.join(case, '0/alpha.bubble.orig')).read()
def field(name, vals, dims):
    t = tmpl.replace('object      alpha.bubble;', f'object      {name};')
    t = re.sub(r'dimensions\s+\[[^\]]*\];', f'dimensions      {dims};', t)
    body = f'nonuniform List<scalar>\n{len(vals)}\n(\n' + '\n'.join(f'{v:.10g}' for v in vals) + '\n)\n'
    return re.sub(r'internalField\s+uniform\s+[^;]+;', lambda m: 'internalField   ' + body + ';', t)
open(os.path.join(case, '0/alpha.bubble'), 'w').write(field('alpha.bubble', alpha.ravel(), '[0 0 0 0 0 0 0]'))
print(f'{nx} x {ny}: bubble area {alpha.sum() * dx * dy:.6f} (exact {np.pi * 0.0625:.6f})')
