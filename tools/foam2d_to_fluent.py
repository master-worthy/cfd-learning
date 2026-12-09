#!/usr/bin/env python3
"""Convert a one-cell-thick 2D OpenFOAM polyMesh (ascii, e.g. from blockMesh) into a 2D Fluent ASCII .msh, so that
multi-block meshes (O-grids, T-junctions) can be given to Fluent users exactly as the OpenFOAM runs used them.

  python tools/foam2d_to_fluent.py <case_dir> <out.msh> <title> patch=bc_type [patch=bc_type ...] [zone:<cellZone>=fluid|solid ...]

The patch of type empty (front and back) is dropped; every other patch becomes a zone with the given Fluent type
(wall, velocity-inlet, pressure-outlet, symmetry, interface, ...). 2D nodes are the polyMesh points on the lower z plane.
If the mesh has cellZones (named blocks in blockMesh), each becomes a Fluent cell zone (type fluid unless given as solid);
cells are renumbered zone by zone, and interior faces between two zones go into a two-sided wall zone <zone0>_to_<zone1>
(Fluent makes the wall/shadow pair on reading it, for conjugate heat transfer).
Faces follow the convention of tools/fluent_msh2d.py: c0 (OpenFOAM owner) on the left of n0 -> n1.
Check the result with fluentMeshToFoam + checkMesh.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fluent_msh2d import BC


def foam_list(path):
    s = open(path).read()
    s = s[s.index('\n(', s.index('FoamFile')) - 20:]     # after the header
    m = re.search(r'\n(\d+)\s*\n\(', s)
    n = int(m.group(1)); body = s[m.end():]
    return n, body


def read_points(case):
    n, body = foam_list(f'{case}/constant/polyMesh/points')
    pts = re.findall(r'\(([^()]+)\)', body)[:n]
    return [tuple(float(v) for v in p.split()) for p in pts]


def read_faces(case):
    n, body = foam_list(f'{case}/constant/polyMesh/faces')
    out = []
    for m in re.finditer(r'(\d+)\(([^()]*)\)', body):
        out.append([int(v) for v in m.group(2).split()])
        if len(out) == n: break
    return out


def read_labels(case, name):
    n, body = foam_list(f'{case}/constant/polyMesh/{name}')
    return [int(v) for v in body[:body.index(')')].split()][:n]


def read_boundary(case):
    s = open(f'{case}/constant/polyMesh/boundary').read()
    s = s[s.index('FoamFile'):]; s = s[s.index('}') + 1:]
    out = []
    for m in re.finditer(r'(\w+)\s*\{([^}]*)\}', s):
        d = dict(re.findall(r'(\w+)\s+([^;]+);', m.group(2)))
        out.append((m.group(1), d['type'], int(d['nFaces']), int(d['startFace'])))
    return out


def read_cell_zones(case):
    path = f'{case}/constant/polyMesh/cellZones'
    if not os.path.exists(path): return []
    s = open(path).read(); s = s[s.index('FoamFile'):]; s = s[s.index('}') + 1:]
    out = []
    for m in re.finditer(r'(\w+)\s*\{[^{}]*?cellLabels\s+List<label>\s*(\d+)\s*\(([^)]*)\)', s):
        out.append((m.group(1), [int(v) for v in m.group(3).split()][:int(m.group(2))]))
    return out


def convert(case, title, bcs, ztypes=None):
    ztypes = ztypes or {}
    P = read_points(case); F = read_faces(case); own = read_labels(case, 'owner'); nei = read_labels(case, 'neighbour')
    zmin = min(p[2] for p in P)
    node2d, idx = {}, {}
    for i, p in enumerate(P):
        if abs(p[2] - zmin) < 1e-12:
            idx[i] = len(node2d) + 1; node2d[i] = p
    ncell = max(own) + 1
    bnd = read_boundary(case)
    def edge(fi, c0, c1):
        f = F[fi]; lo = [v for v in f if v in idx]
        assert len(lo) == 2, (fi, f)
        a, b = lo
        cx = sum(P[v][0] for v in f) / len(f); cy = sum(P[v][1] for v in f) / len(f)
        oc = cell_centre[c0]
        nx, ny = cx - oc[0], cy - oc[1]               # direction from owner centre to face centre
        dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]
        if dy * nx - dx * ny < 0: a, b = b, a        # owner must lie on the left of a -> b, i.e. outward normal on the right
        return (idx[a], idx[b], c0 + 1, c1 + 1 if c1 >= 0 else 0)
    # cell centres from the 2D nodes of each cell's faces
    acc = [[0.0, 0.0, 0] for _ in range(ncell)]
    for fi, f in enumerate(F):
        for c in ([own[fi]] + ([nei[fi]] if fi < len(nei) else [])):
            for v in f:
                if v in idx: acc[c][0] += P[v][0]; acc[c][1] += P[v][1]; acc[c][2] += 1
    cell_centre = [(a / k, b / k) for a, b, k in acc]
    czones = read_cell_zones(case) or [('fluid', list(range(ncell)))]
    assert sum(len(c) for _, c in czones) == ncell, 'cellZones must cover every cell exactly once'
    zone_of, new_id = [0] * ncell, [0] * ncell
    k = 0
    for z, (zname, cells) in enumerate(czones):
        for c in cells: zone_of[c] = z; new_id[c] = k; k += 1
    def renum(e):
        a, b, c0, c1 = e
        return (a, b, new_id[c0 - 1] + 1, new_id[c1 - 1] + 1 if c1 > 0 else 0)
    inner = {}                                          # (zone, zone) -> faces
    for fi in range(len(nei)):
        key = tuple(sorted((zone_of[own[fi]], zone_of[nei[fi]])))
        inner.setdefault(key, []).append(renum(edge(fi, own[fi], nei[fi])))
    facezones = []
    for (z0, z1), faces in sorted(inner.items()):
        if z0 == z1: facezones.append((f'interior-{czones[z0][0]}', 'interior', faces))
        else: facezones.append((f'{czones[z0][0]}_to_{czones[z1][0]}', 'wall', faces))
    for name, typ, nf, start in bnd:
        if typ == 'empty': continue
        assert name in bcs, f'no Fluent type given for patch {name}'
        facezones.append((name, bcs[name], [renum(edge(fi, own[fi], -1)) for fi in range(start, start + nf)]))
    nn = len(node2d); nfaces = sum(len(z[2]) for z in facezones)
    out = [f'(0 "{title}")', '(2 2)', f'(10 (0 1 {nn:x} 0 2))', f'(12 (0 1 {ncell:x} 0))', f'(13 (0 1 {nfaces:x} 0))',
           f'(10 (1 1 {nn:x} 1 2)', '(']
    for i in sorted(node2d, key=lambda i: idx[i]):
        out.append(f'{P[i][0]:.12e} {P[i][1]:.12e}')
    out += ['))']
    zid, firstc, names = 2, 1, []
    for zname, cells in czones:
        out.append(f'(12 ({zid:x} {firstc:x} {firstc + len(cells) - 1:x} 1 3))')
        names.append((zid, ztypes.get(zname, 'fluid'), zname)); firstc += len(cells); zid += 1
    first = 1
    for name, typ, faces in facezones:
        last = first + len(faces) - 1
        out += [f'(13 ({zid:x} {first:x} {last:x} {BC[typ]:x} 2)', '(']
        out += [' '.join(f'{v:x}' for v in f) for f in faces]
        out += ['))']
        names.append((zid, typ, name))
        first, zid = last + 1, zid + 1
    out += [f'(45 ({z} {t} {n})())' for z, t, n in names]
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    case, outp, title = sys.argv[1:4]
    bcs = dict(a.split('=') for a in sys.argv[4:] if not a.startswith('zone:'))
    zt = dict(a[5:].split('=') for a in sys.argv[4:] if a.startswith('zone:'))
    open(outp, 'w').write(convert(case, title, bcs, zt))
    print('wrote', outp)
