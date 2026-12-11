#!/usr/bin/env python3
"""L7-P12: write the eccentric journal bearing as a 2D quad mesh in Fluent ASCII .msh format, with two cell zones.
Inner cylinder r1 = 0.02 m at (0, -0.01), outer cylinder r2 = 0.04 m at the origin, rotor ring to rm = 0.026 m around the
inner cylinder. Grid lines run on rays from the inner centre, as in tools/make_l7p12_cases.py.
Zones: cell zones rotor and stator; walls inner and outer; non-conformal pair rotor-interface / stator-interface (the
nodes on r = rm are duplicated, so Fluent needs a mesh interface between them).
  python tools/fluent_bearing2d.py <n_theta> <n_rotor> <n_stator> <out.msh>
Face convention as tools/fluent_msh2d.py: n0 n1 c0 c1 with c0 the cell on the left of n0 -> n1.
"""
import math, os, sys
R1, R2, E, RM = 0.02, 0.04, 0.01, 0.026
BC = {'interior': 2, 'wall': 3, 'interface': 24}

def ray(r, a, centred_inner):
    dx, dy = math.cos(a), math.sin(a)
    if centred_inner: return r * dx, -E + r * dy
    b = -E * dy; t = -b + math.sqrt(b * b - E * E + r * r); return t * dx, -E + t * dy

def build(nt, nrr, nrs):
    xy, quads = [], []          # quads: (zone, n0, n1, n2, n3) counter-clockwise
    rows = []
    # rotor rows: radius from R1 to RM (circles round the inner centre)
    for j in range(nrr + 1):
        r = R1 + (RM - R1) * j / nrr; rows.append(('rotor', [len(xy) + i for i in range(nt)])); xy += [ray(r, 2 * math.pi * i / nt, True) for i in range(nt)]
    rot = rows[:]
    rows = []
    for j in range(nrs + 1):    # stator rows: blend from the rm circle to the outer circle along each ray
        s = j / nrs; base = len(xy); pts = []
        for i in range(nt):
            a = 2 * math.pi * i / nt; p0 = ray(RM, a, True); p1 = ray(R2, a, False)
            pts.append((p0[0] + s * (p1[0] - p0[0]), p0[1] + s * (p1[1] - p0[1])))
        rows.append(('stator', [base + i for i in range(nt)])); xy += pts
    sta = rows
    for zone, R in (('rotor', rot), ('stator', sta)):
        for j in range(len(R) - 1):
            a, b = R[j][1], R[j + 1][1]
            for i in range(nt):
                quads.append((zone, a[i], b[i], b[(i + 1) % nt], a[(i + 1) % nt]))   # counter-clockwise (interior on the left of each edge)
    return xy, quads, rot, sta

def write(nt, nrr, nrs, out):
    xy, quads, rot, sta = build(nt, nrr, nrs)
    zone_of = {}; edges = {}
    order = [q for q in quads if q[0] == 'rotor'] + [q for q in quads if q[0] == 'stator']
    for c, q in enumerate(order, 1):
        ns = [v + 1 for v in q[1:]]
        for k in range(4):
            n0, n1 = ns[k], ns[(k + 1) % 4]; key = (min(n0, n1), max(n0, n1))
            if key in edges: edges[key][3] = c
            else: edges[key] = [n0, n1, c, 0]
    nrot = sum(1 for q in quads if q[0] == 'rotor')
    sets = {'interior-rotor': [], 'interior-stator': [], 'inner': [], 'outer': [], 'rotor-interface': [], 'stator-interface': []}
    inner_nodes = {v + 1 for v in rot[0][1]}; rm_rot = {v + 1 for v in rot[-1][1]}; rm_sta = {v + 1 for v in sta[0][1]}; outer_nodes = {v + 1 for v in sta[-1][1]}
    for f in edges.values():
        if f[3]: sets['interior-rotor' if f[2] <= nrot else 'interior-stator'].append(f); continue
        ns = {f[0], f[1]}
        name = 'inner' if ns <= inner_nodes else 'rotor-interface' if ns <= rm_rot else 'stator-interface' if ns <= rm_sta else 'outer'
        sets[name].append(f)
    nn, nc, nf = len(xy), len(order), len(edges)
    o = ['(0 "L7-P12 eccentric journal bearing, rotor and stator zones")', '(2 2)', f'(10 (0 1 {nn:x} 0 2))', f'(12 (0 1 {nc:x} 0))', f'(13 (0 1 {nf:x} 0))', f'(10 (1 1 {nn:x} 1 2)', '(']
    o += [f'{x:.12e} {y:.12e}' for x, y in xy] + ['))', f'(12 (2 1 {nrot:x} 1 3))', f'(12 (3 {nrot + 1:x} {nc:x} 1 3))']
    first, zid = 1, 4; names = [(2, 'fluid', 'rotor'), (3, 'fluid', 'stator')]
    for name, typ in (('interior-rotor', 'interior'), ('interior-stator', 'interior'), ('inner', 'wall'), ('outer', 'wall'), ('rotor-interface', 'interface'), ('stator-interface', 'interface')):
        faces = sets[name]; last = first + len(faces) - 1
        o += [f'(13 ({zid:x} {first:x} {last:x} {BC[typ]:x} 2)', '('] + [' '.join(f'{v:x}' for v in f) for f in faces] + ['))']
        names.append((zid, typ, name)); first, zid = last + 1, zid + 1
    o += [f'(45 ({z} {t} {n})())' for z, t, n in names]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); open(out, 'w').write('\n'.join(o) + '\n')
    print(f'{out}: {nc} cells (rotor {nrot}), faces: ' + ', '.join(f'{k} {len(v)}' for k, v in sets.items()))

if __name__ == '__main__':
    write(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
