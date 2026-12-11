#!/usr/bin/env python3
"""Write a 2D triangle mesh of a circular cylinder inside a circular far wall, in Fluent ASCII .msh format (gmsh meshes it).
Used for L7-P03 (remeshing needs triangles in 2D).
  python tools/fluent_tri2d.py <R> <Rb> <h_cylinder> <h_far> <out.msh> [title]
Zones: cylinder (wall), outer (wall), interior-fluid, fluid. Needs the gmsh command line program (gmsh.info).
Face convention as tools/fluent_msh2d.py: n0 n1 c0 c1 with c0 the cell on the left of n0 -> n1.
"""
import os, subprocess, sys, tempfile

def gmsh_tri(R, RB, h1, h2):
    geo = f'''SetFactory("OpenCASCADE");
Disk(1) = {{0, 0, 0, {RB}}};
Disk(2) = {{0, 0, 0, {R}}};
BooleanDifference(3) = {{ Surface{{1}}; Delete; }}{{ Surface{{2}}; Delete; }};
Physical Surface("fluid") = {{3}};
Field[1] = MathEval; Field[1].F = "min({h1} + 0.12*(Sqrt(x*x + y*y) - {R}), {h2})";   // size grows 12 % of the distance from the cylinder
Background Field = 1;
Mesh.MeshSizeExtendFromBoundary = 0; Mesh.MeshSizeFromPoints = 0; Mesh.MeshSizeFromCurvature = 0;
Mesh.Algorithm = 6;
'''
    d = tempfile.mkdtemp(); g = os.path.join(d, 'm.geo'); m = os.path.join(d, 'm.msh')
    open(g, 'w').write(geo)
    subprocess.run(['gmsh', g, '-2', '-format', 'msh2', '-o', m], check=True, capture_output=True)
    L = open(m).read().split('\n')
    i = L.index('$Nodes'); nn = int(L[i + 1]); nodes = {}
    for l in L[i + 2:i + 2 + nn]:
        t = l.split(); nodes[int(t[0])] = (float(t[1]), float(t[2]))
    i = L.index('$Elements'); ne = int(L[i + 1]); tris, lines = [], []
    for l in L[i + 2:i + 2 + ne]:
        t = list(map(int, l.split()))
        if t[1] == 2: tris.append(t[-3:])
        elif t[1] == 1: lines.append(t[-2:])
    return nodes, tris

def to_fluent(nodes, tris, R, RB, title):
    import math
    ids = sorted({n for t in tris for n in t}); nid = {n: k + 1 for k, n in enumerate(ids)}
    xy = [nodes[n] for n in ids]
    edges = {}
    for c, t in enumerate(tris, 1):
        a, b, cc = [nid[n] for n in t]
        x = [xy[v - 1] for v in (a, b, cc)]
        if (x[1][0]-x[0][0])*(x[2][1]-x[0][1]) - (x[1][1]-x[0][1])*(x[2][0]-x[0][0]) < 0: b, cc = cc, b   # counter-clockwise
        for n0, n1 in ((a, b), (b, cc), (cc, a)):    # cell on the left of n0 -> n1
            k = (min(n0, n1), max(n0, n1))
            if k in edges: edges[k][3] = c
            else: edges[k] = [n0, n1, c, 0]
    inter, cyl, out = [], [], []
    for f in edges.values():
        if f[3]: inter.append(f)
        else:
            r = math.hypot(*xy[f[0] - 1]); (cyl if r < 0.5 * (R + RB) else out).append(f)
    nn, nc = len(xy), len(tris); nf = len(edges)
    o = [f'(0 "{title}")', '(2 2)', f'(10 (0 1 {nn:x} 0 2))', f'(12 (0 1 {nc:x} 0))', f'(13 (0 1 {nf:x} 0))', f'(10 (1 1 {nn:x} 1 2)', '(']
    o += [f'{x:.12e} {y:.12e}' for x, y in xy] + ['))', f'(12 (2 1 {nc:x} 1 1))']
    first, zid, names = 1, 3, [(2, 'fluid', 'fluid'), (3, 'interior', 'interior-fluid')]
    for name, bc, typ, faces in (('interior-fluid', 2, 'interior', inter), ('cylinder', 3, 'wall', cyl), ('outer', 3, 'wall', out)):
        last = first + len(faces) - 1
        o += [f'(13 ({zid:x} {first:x} {last:x} {bc:x} 2)', '('] + [' '.join(f'{v:x}' for v in f) for f in faces] + ['))']
        if typ != 'interior': names.append((zid, typ, name))
        first, zid = last + 1, zid + 1
    o += [f'(45 ({z} {t} {n})())' for z, t, n in names]
    return '\n'.join(o) + '\n', nc, len(cyl), len(out)

if __name__ == '__main__':
    R, RB, h1, h2 = map(float, sys.argv[1:5]); out = sys.argv[5]; title = sys.argv[6] if len(sys.argv) > 6 else 'cylinder in a circular far wall'
    nodes, tris = gmsh_tri(R, RB, h1, h2)
    txt, nc, ncyl, nout = to_fluent(nodes, tris, R, RB, title)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); open(out, 'w').write(txt)
    print(f'{out}: {nc} triangles, {ncyl} faces on the cylinder, {nout} on the far wall')
