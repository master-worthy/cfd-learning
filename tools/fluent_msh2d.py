#!/usr/bin/env python3
"""Write structured 2D quad meshes in Fluent ASCII .msh format, and compare two .msh files topologically.

  python tools/fluent_msh2d.py pipe <L> <R> <nx> <ny> <out.msh>      # axisymmetric pipe, zones inlet / outlet / wall / axis
  python tools/fluent_msh2d.py plate <nx_runin> <nx_plate> <ny> <out.msh>   # flat plate (L1-P04), zones inlet/outlet/top/runin/plate
  python tools/fluent_msh2d.py halfchannel <L> <h> <nx> <ny> <ratio> <out.msh>   # L2-P02, zones inlet/outlet (make periodic), wall, top (symmetry)
  python tools/fluent_msh2d.py cavity <N> <out.msh>                    # unit-square cavity, zones lid / walls
  python tools/fluent_msh2d.py heatedcavity <N> <out.msh>              # unit-square cavity, zones hot (x=0) / cold (x=1) / adiabatic
  python tools/fluent_msh2d.py ramp <n_runin> <n_ramp> <ny> <out.msh>   # L4-P03 10-degree ramp, zones inlet/outlet/top/runin/ramp
  python tools/fluent_msh2d.py annulus <R1> <R2> <n_theta> <n_r> <out.msh>   # L4-P04 Taylor-Couette O-grid, zones inner / outer
  python tools/fluent_msh2d.py channel <L> <H> <nx> <ny> <out.msh> [problem id]   # channel, zones inlet / outlet / top / bottom
  python tools/fluent_msh2d.py piston <L> <H> <nx> <ny> <out.msh>    # L7-P01, zones piston (wall) / outlet / top / bottom
  python tools/fluent_msh2d.py tube <L> <H> <nx> <ny> <out.msh>      # L7-P04, zones piston / endwall (walls), sides (symmetry)
  python tools/fluent_msh2d.py box <L> <H> <nx> <ny> <out.msh> [problem id]   # closed box, zones bottom / top / sides (walls)
  python tools/fluent_msh2d.py tank <L> <H> <nx> <ny> <out.msh> [problem id]   # open tank, zones floor / walls / atmosphere
  python tools/fluent_msh2d.py compare <a.msh> <b.msh>                 # same nodes, faces, cells and zones?

Format (Fluent mesh file sections, hex indices): (10) nodes, (12) cells, (13) faces with n0 n1 c0 c1 where c0
is the cell on the left of n0 -> n1 and c1 = 0 on boundaries, (45) zone names. Faces are 2-node lines in 2D.
Fluent BC type codes used: 2 interior, 3 wall, 4 pressure-inlet... here 10 velocity-inlet, 5 pressure-outlet.
"""
import re, sys

BC = {'interior': 2, 'wall': 3, 'pressure-inlet': 4, 'pressure-outlet': 5, 'symmetry': 7, 'pressure-far-field': 9, 'velocity-inlet': 10, 'interface': 24, 'axis': 37}


def structured(xs, ys, sides, title, nodexy=None):
    """sides: dict side -> (zone_name, bc_type) for 'bottom', 'right', 'top', 'left'. Sides with the same
    zone name are merged into one zone."""
    nx, ny = len(xs) - 1, len(ys) - 1
    node = lambda i, j: j * (nx + 1) + i + 1
    cell = lambda i, j: j * nx + i + 1
    interior = []
    for j in range(ny):                 # vertical interior faces, upward: left cell (i-1), right cell (i)
        for i in range(1, nx):
            interior.append((node(i, j), node(i, j + 1), cell(i - 1, j), cell(i, j)))
    for j in range(1, ny):              # horizontal interior faces, leftward: left (below) = cell(i, j-1)
        for i in range(nx):
            interior.append((node(i + 1, j), node(i, j), cell(i, j - 1), cell(i, j)))
    # boundary faces oriented so the fluid cell is on the left (counter-clockwise around the domain)
    bfaces = {
        'bottom': [(node(i, 0), node(i + 1, 0), cell(i, 0), 0) for i in range(nx)],
        'right': [(node(nx, j), node(nx, j + 1), cell(nx - 1, j), 0) for j in range(ny)],
        'top': [(node(i + 1, ny), node(i, ny), cell(i, ny - 1), 0) for i in range(nx)],
        'left': [(node(0, j + 1), node(0, j), cell(0, j), 0) for j in range(ny)],
    }
    zones = []   # (name, type, faces)
    if sides['bottom'][0] == 'split':            # ('split', i0, (name, type) for faces i < i0, (name, type) for i >= i0)
        _, i0, za, zb = sides['bottom']
        bfaces['bottom_a'], bfaces['bottom_b'] = bfaces['bottom'][:i0], bfaces['bottom'][i0:]
        sides = dict(sides, bottom_a=za, bottom_b=zb)
    for side in ('top', 'bottom_a', 'bottom_b', 'left', 'right') if 'bottom_a' in sides else ('top', 'bottom', 'left', 'right'):
        name, typ = sides[side]
        z = next((z for z in zones if z[0] == name), None)
        if z: z[2].extend(bfaces[side])
        else: zones.append((name, typ, list(bfaces[side])))
    nn, nc = (nx + 1) * (ny + 1), nx * ny
    nf = len(interior) + sum(len(z[2]) for z in zones)
    out = [f'(0 "{title}")', '(2 2)', f'(10 (0 1 {nn:x} 0 2))', f'(12 (0 1 {nc:x} 0))', f'(13 (0 1 {nf:x} 0))',
           f'(10 (1 1 {nn:x} 1 2)', '(']
    out += [f'{x:.12e} {y:.12e}' for y in ys for x in xs] if nodexy is None else \
           [f'{nodexy(i, j)[0]:.12e} {nodexy(i, j)[1]:.12e}' for j in range(ny + 1) for i in range(nx + 1)]
    out += ['))', f'(12 (2 1 {nc:x} 1 3))']
    first, zid, names = 1, 3, [(2, 'fluid', 'fluid'), (3, 'interior', 'interior-fluid')]
    for name, typ, faces in [('interior-fluid', 'interior', interior)] + zones:
        last = first + len(faces) - 1
        out += [f'(13 ({zid:x} {first:x} {last:x} {BC[typ]:x} 2)', '(']
        out += [' '.join(f'{v:x}' for v in f) for f in faces]
        out += ['))']
        if typ != 'interior': names.append((zid, typ, name))
        first, zid = last + 1, zid + 1
    out += [f'(45 ({z} {t} {n})())' for z, t, n in names]
    return '\n'.join(out) + '\n'


def annulus(r1, r2, nt, nr, inner, outer, title):
    """O-grid annulus r1..r2, nt cells round (wrapping, no seam boundary), nr radial. inner/outer: (zone_name, bc_type).
    Index i runs clockwise (theta = -2 pi i / nt) so the faces keep the orientation convention of structured()."""
    import math
    node = lambda i, j: j * nt + (i % nt) + 1
    cell = lambda i, j: j * nt + (i % nt) + 1
    interior = [(node(i, j), node(i, j + 1), cell(i - 1, j), cell(i, j)) for j in range(nr) for i in range(nt)]
    interior += [(node(i + 1, j), node(i, j), cell(i, j - 1), cell(i, j)) for j in range(1, nr) for i in range(nt)]
    zones = [(inner[0], inner[1], [(node(i, 0), node(i + 1, 0), cell(i, 0), 0) for i in range(nt)]),
             (outer[0], outer[1], [(node(i + 1, nr), node(i, nr), cell(i, nr - 1), 0) for i in range(nt)])]
    nn, nc = nt * (nr + 1), nt * nr
    nf = len(interior) + sum(len(z[2]) for z in zones)
    out = [f'(0 "{title}")', '(2 2)', f'(10 (0 1 {nn:x} 0 2))', f'(12 (0 1 {nc:x} 0))', f'(13 (0 1 {nf:x} 0))',
           f'(10 (1 1 {nn:x} 1 2)', '(']
    for j in range(nr + 1):
        r = r1 + (r2 - r1) * j / nr
        for i in range(nt):
            t = -2 * math.pi * i / nt
            out.append(f'{r * math.cos(t):.12e} {r * math.sin(t):.12e}')
    out += ['))', f'(12 (2 1 {nc:x} 1 3))']
    first, zid, names = 1, 3, [(2, 'fluid', 'fluid'), (3, 'interior', 'interior-fluid')]
    for name, typ, faces in [('interior-fluid', 'interior', interior)] + zones:
        last = first + len(faces) - 1
        out += [f'(13 ({zid:x} {first:x} {last:x} {BC[typ]:x} 2)', '(']
        out += [' '.join(f'{v:x}' for v in f) for f in faces]
        out += ['))']
        if typ != 'interior': names.append((zid, typ, name))
        first, zid = last + 1, zid + 1
    out += [f'(45 ({z} {t} {n})())' for z, t, n in names]
    return '\n'.join(out) + '\n'


def parse(path):
    txt = open(path).read()
    nodes = re.search(r'\(10 \(1 \w+ \w+ 1 2\)\s*\(([^)]*)\)', txt).group(1).split('\n')
    pts = [tuple(round(float(v), 10) for v in l.split()) for l in nodes if l.strip()]
    names = {int(z, 16): (t, n) for z, t, n in re.findall(r'\(45 \((\w+) ([\w-]+) ([\w-]+)\)\(\)\)', txt)}
    faces = {}
    for m in re.finditer(r'\(13 \((\w+) (\w+) (\w+) (\w+) (\w+)\)\s*\(([^)]*)\)', txt):
        zone = names.get(int(m.group(1), 16), ('?', '?'))
        for l in m.group(6).strip().split('\n'):
            n0, n1, c0, c1 = (int(v, 16) for v in l.split())
            a, b = pts[n0 - 1], pts[n1 - 1]
            key = frozenset((a, b))
            faces[key] = (zone[1] if zone[0] != 'interior' else 'interior', (a, b, c0 != 0, c1 != 0))
    cells = re.search(r'\(12 \(\w+ 1 (\w+) 1 (\w+)\)\)', txt)
    return set(pts), faces, int(cells.group(1), 16), sorted(n for t, n in names.values())


def compare(a, b):
    pa, fa, ca, na = parse(a); pb, fb, cb, nb = parse(b)
    ok = pa == pb and ca == cb and na == nb and set(fa) == set(fb)
    zone_mismatch = sum(1 for k in fa if k in fb and fa[k][0] != fb[k][0])
    print(f'nodes {len(pa)} vs {len(pb)}, cells {ca} vs {cb}, zones {na} vs {nb}, faces {len(fa)} vs {len(fb)}, zone mismatches {zone_mismatch}')
    print('SAME TOPOLOGY' if ok and zone_mismatch == 0 else 'DIFFERENT')
    return ok and zone_mismatch == 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'cavity':
        N = int(a[1]); g = [k / N for k in range(N + 1)]
        open(a[2], 'w').write(structured(g, g, {'top': ('lid', 'wall'), 'bottom': ('walls', 'wall'), 'left': ('walls', 'wall'), 'right': ('walls', 'wall')},
                                         f'Lid-driven cavity {N}x{N} uniform quad mesh, L=1.0 m. CFD Learning L1-P01.'))
    elif a and a[0] == 'heatedcavity':  # L3-P02: left wall hot, right wall cold, top and bottom adiabatic
        N = int(a[1]); g = [k / N for k in range(N + 1)]
        open(a[2], 'w').write(structured(g, g, {'left': ('hot', 'wall'), 'right': ('cold', 'wall'), 'top': ('adiabatic', 'wall'), 'bottom': ('adiabatic', 'wall')},
                                         f'Differentially heated cavity {N}x{N} uniform quad mesh, L=1.0 m. CFD Learning L3-P02.'))
    elif a and a[0] == 'ramp':          # L4-P03: run-in -0.5..0 (symmetry), 10-degree ramp 0..1.5 (wall), top y = 1.5; columns follow the ramp
        import math
        n1, n2, ny = int(a[1]), int(a[2]), int(a[3]); t = math.tan(math.radians(10.0))
        xs = [-0.5 + 0.5 * k / n1 for k in range(n1)] + [1.5 * k / n2 for k in range(n2 + 1)]; ys = [k / ny for k in range(ny + 1)]
        def nodexy(i, j):
            x = xs[i]; yb = max(x, 0.0) * t
            return x, yb + (1.5 - yb) * j / ny
        open(a[4], 'w').write(structured(xs, ys, {'left': ('inlet', 'pressure-far-field'), 'right': ('outlet', 'pressure-outlet'),
                                                  'top': ('top', 'symmetry'), 'bottom': ('split', n1, ('runin', 'symmetry'), ('ramp', 'wall'))},
                                         f'Supersonic ramp {n1}+{n2}x{ny} quad mesh, run-in -0.5..0 m, 10 deg ramp 0..1.5 m, top y=1.5 m. CFD Learning L4-P03.', nodexy))
    elif a and a[0] == 'annulus':       # L4-P04 Taylor-Couette: zones inner / outer (walls)
        r1, r2, nt, nr = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        open(a[5], 'w').write(annulus(r1, r2, nt, nr, ('inner', 'wall'), ('outer', 'wall'),
                                      f'Annulus {nt}x{nr} O-grid, R1={r1} m, R2={r2} m. CFD Learning L4-P04.'))
    elif a and a[0] == 'channel':
        L, H, nx, ny = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        xs = [L * k / nx for k in range(nx + 1)]; ys = [H * k / ny for k in range(ny + 1)]
        open(a[5], 'w').write(structured(xs, ys, {'left': ('inlet', 'velocity-inlet'), 'right': ('outlet', 'pressure-outlet'),
                                                  'top': ('top', 'wall'), 'bottom': ('bottom', 'wall')},
                                         f'Plane channel {nx}x{ny} uniform quad mesh, L={L} m, H={H} m. CFD Learning (' + (a[6] if len(a) > 6 else 'L1-P02') + ').'))
    elif a and a[0] == 'piston':        # L7-P01: piston (wall, x = 0), outlet (pressure-outlet), top and bottom (walls, set to slip)
        L, H, nx, ny = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        xs = [L * k / nx for k in range(nx + 1)]; ys = [H * k / ny for k in range(ny + 1)]
        open(a[5], 'w').write(structured(xs, ys, {'left': ('piston', 'wall'), 'right': ('outlet', 'pressure-outlet'), 'top': ('top', 'wall'), 'bottom': ('bottom', 'wall')},
                                         f'Piston channel {nx}x{ny} uniform quad mesh, {L} x {H}. CFD Learning (L7-P01).'))
    elif a and a[0] == 'tube':          # L7-P04: piston (wall, x = 0), endwall (wall, x = L), sides (symmetry)
        L, H, nx, ny = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        xs = [L * k / nx for k in range(nx + 1)]; ys = [H * k / ny for k in range(ny + 1)]
        open(a[5], 'w').write(structured(xs, ys, {'left': ('piston', 'wall'), 'right': ('endwall', 'wall'), 'top': ('sides', 'symmetry'), 'bottom': ('sides', 'symmetry')},
                                         f'Closed tube {nx}x{ny} uniform quad mesh, {L} x {H}. CFD Learning (L7-P04).'))
    elif a and a[0] == 'box':           # closed box (L5-P02 bubble): zones bottom / top / sides, all walls
        L, H, nx, ny = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        xs = [L * k / nx for k in range(nx + 1)]; ys = [H * k / ny for k in range(ny + 1)]
        open(a[5], 'w').write(structured(xs, ys, {'left': ('sides', 'wall'), 'right': ('sides', 'wall'), 'top': ('top', 'wall'), 'bottom': ('bottom', 'wall')},
                                         f'Closed box {nx}x{ny} uniform quad mesh, {L} x {H}. CFD Learning (' + (a[6] if len(a) > 6 else 'L5-P02') + ').'))
    elif a and a[0] == 'tank':          # open tank (L5-P01 dam break): zones floor / walls (wall), atmosphere (pressure-outlet)
        L, H, nx, ny = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        xs = [L * k / nx for k in range(nx + 1)]; ys = [H * k / ny for k in range(ny + 1)]
        open(a[5], 'w').write(structured(xs, ys, {'left': ('walls', 'wall'), 'right': ('walls', 'wall'), 'top': ('atmosphere', 'pressure-outlet'), 'bottom': ('floor', 'wall')},
                                         f'Open tank {nx}x{ny} uniform quad mesh, {L} x {H} m. CFD Learning (' + (a[6] if len(a) > 6 else 'L5-P01') + ').'))
    elif a and a[0] == 'pipe':          # axisymmetric: x = axis, y = radius; bottom edge is the axis
        L, R, nx, ny = float(a[1]), float(a[2]), int(a[3]), int(a[4])
        xs = [L * k / nx for k in range(nx + 1)]; ys = [R * k / ny for k in range(ny + 1)]
        open(a[5], 'w').write(structured(xs, ys, {'left': ('inlet', 'velocity-inlet'), 'right': ('outlet', 'pressure-outlet'),
                                                  'top': ('wall', 'wall'), 'bottom': ('axis', 'axis')},
                                         f'Axisymmetric pipe {nx}x{ny} uniform quad mesh, L={L} m, R={R} m (x = axis). CFD Learning L1-P03 / L3-P01.'))
    elif a and a[0] == 'plate':         # L1-P04 flat plate, same blocks and grading as the OpenFOAM blockMeshDict
        nx1, nx2, ny = int(a[1]), int(a[2]), int(a[3])
        def graded(x0, x1, n, ratio):  # blockMesh simpleGrading: last cell / first cell = ratio, geometric
            if abs(ratio - 1) < 1e-12: return [x0 + (x1 - x0) * k / n for k in range(n + 1)]
            q = ratio ** (1 / (n - 1)); w = [q ** k for k in range(n)]; t = sum(w); out = [x0]
            for wk in w: out.append(out[-1] + (x1 - x0) * wk / t)
            return out
        xs = graded(-0.25, 0, nx1, 0.25)[:-1] + graded(0, 1, nx2, 4.0); ys = graded(0, 0.3, ny, 20.0)
        open(a[4], 'w').write(structured(xs, ys, {'left': ('inlet', 'velocity-inlet'), 'right': ('outlet', 'pressure-outlet'),
                                                  'top': ('top', 'pressure-outlet'),
                                                  'bottom': ('split', nx1, ('runin', 'symmetry'), ('plate', 'wall'))},
                                         f'Flat plate {nx1}+{nx2}x{ny} graded quad mesh, run-in -0.25..0 m, plate 0..1 m, height 0.3 m. CFD Learning L1-P04.'))
    elif a and a[0] == 'halfchannel':   # L2-P02: wall at y = 0, symmetry at y = H, cells graded to the wall (ratio = last/first)
        L, H, nx, ny, ratio = float(a[1]), float(a[2]), int(a[3]), int(a[4]), float(a[5])
        q = ratio ** (1 / (ny - 1)) if ny > 1 and ratio != 1 else 1.0
        w = [q ** k for k in range(ny)]; t = sum(w); ys = [0.0]
        for wk in w: ys.append(ys[-1] + H * wk / t)
        xs = [L * k / nx for k in range(nx + 1)]
        open(a[6], 'w').write(structured(xs, ys, {'left': ('inlet', 'velocity-inlet'), 'right': ('outlet', 'pressure-outlet'),
                                                  'top': ('top', 'symmetry'), 'bottom': ('wall', 'wall')},
                                         f'Half channel {nx}x{ny}, L={L} m, h={H} m, wall grading {ratio:g}. CFD Learning L2-P02.'))
    elif a and a[0] == 'compare':
        sys.exit(0 if compare(a[1], a[2]) else 1)
    else:
        print(__doc__); sys.exit(2)
