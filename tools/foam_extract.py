#!/usr/bin/env python3
"""Extract the cell-centre velocity of a uniform N x N blockMesh cavity into a small CSV.gz (x, y, Ux, Uy).
Usage: foam_extract.py <time>/U <N> <out.csv.gz>"""
import gzip, re, sys

path, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
txt = open(path).read()
m = re.search(r'internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\((.*?)\)\s*;', txt, re.S)
n = int(m.group(1)); assert n == N * N, (n, N)
vals = re.findall(r'\(([^()]+)\)', m.group(2))
h = 1.0 / N
with gzip.open(out, 'wt') as fh:
    fh.write('x,y,Ux,Uy\n')
    for k, v in enumerate(vals):
        i, j = k % N, k // N          # blockMesh numbering: x fastest, then y
        ux, uy, _ = map(float, v.split())
        fh.write(f'{(i+0.5)*h:.6f},{(j+0.5)*h:.6f},{ux:.9g},{uy:.9g}\n')
