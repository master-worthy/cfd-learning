#!/usr/bin/env python3
"""Print x, y, overset cell type (0 calculated, 1 interpolated, 2 hole) for every cell at one time of an OpenFOAM ESI overset case.
Run inside the case after: postProcess -func writeCellCentres -time <t>.   Usage: python3 l7p10_celltypes.py <t>"""
import re, sys
t = sys.argv[1]
def rd(p):
    s = open(p).read(); i = s.index('internalField'); m = re.search(r'nonuniform List<\w+>\s*\n?(\d+)\s*\n?\(', s[i:])
    return int(m.group(1)), s[i + m.end():]
n, b = rd(f'{t}/C'); pts = re.findall(r'\(([^()]+)\)', b)[:n]
n2, b2 = rd(f'{t}/cellTypes'); ty = b2.split(')')[0].split()[:n2]
print('x,y,type')
for p, c in zip(pts, ty):
    x, y, z = p.split(); print(f'{float(x):.5f},{float(y):.5f},{int(float(c))}')
