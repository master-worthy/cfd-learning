"""Mesh figures for every problem, drawn from the downloadable Fluent mesh files (cases/<P>/fluent-meshes/*.msh).

Each figure shows the coarsest downloadable mesh: interior faces in light grey (light brown in solid zones)
and every boundary zone in its own colour, labelled with the zone name and type exactly as Fluent will list
them under Boundary Conditions. Writes src/content/problems/<L>/<P>/fig/<prefix>-fluent-mesh.svg.

Usage: python3 tools/plot_meshes.py [problem-id ...]     (default: every problem in PROBLEMS)
"""
import os, re, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, INK = '#0f2f57', '#1d2433'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.titlesize': 10.5,
                     'axes.titleweight': 'bold', 'axes.titlecolor': NAVY, 'legend.frameon': False,
                     'svg.hashsalt': 'cfd-learning'})

# problem id: (content folder, figure prefix, mesh file, optional (xmin, xmax, ymin, ymax) view window, note)
PROBLEMS = {
    'L1-P02': ('L1/P02-couette-poiseuille', 'p02', 'channel_developing_200x20.msh', (0, 2, None, None), 'first 2 m of 20 m shown'),
    'L1-P03': ('L1/P03-laminar-pipe', 'p03', 'pipe_axisym_150x10.msh', (0, 3, None, None), 'first 3 m of 15 m shown'),
    'L1-P04': ('L1/P04-flat-plate', 'p04', 'flat_plate_100x50.msh', None, ''),
    'L2-P02': ('L2/P02-turbulent-channel', 'l2p02', 'halfchannel_wallresolved_4x80.msh', None, ''),
    'L3-P01': ('L3/P01-heated-pipe', 'l3p01', 'heated_pipe_axisym_800x20.msh', (0, 2, None, None), 'first 2 m of 40 m shown'),
    'L3-P02': ('L3/P02-heated-cavity', 'l3p02', 'heated_cavity_40x40.msh', None, ''),
    'L3-P03': ('L3/P03-counterflow-exchanger', 'l3p03', 'counterflow_N1_2400cells.msh', (0, 0.1, None, None), 'first 0.1 m of 1 m, height stretched 3x'),
    'L3-P05': ('L3/P05-radiation-enclosure', 'l3p05', 'enclosure_40x40.msh', None, ''),
    'L4-P01': ('L4/P01-cylinder-re100', 'l4p01', 'cylinder_N2_16800cells.msh', (0, 0.8, None, None), 'first 0.8 m of 2.2 m shown'),
    'L4-P02': ('L4/P02-sod-shock-tube', 'l4p02', 'shock_tube_400x1.msh', (0.45, 0.55, None, None), 'middle 10 % shown'),
    'L4-P03': ('L4/P03-supersonic-wedge', 'l4p03', 'ramp_80x60.msh', None, ''),
    'L4-P04': ('L4/P04-taylor-couette', 'l4p04', 'annulus_96x20.msh', None, ''),
    'L4-P05': ('L4/P05-sliding-mesh', 'l4p05', 'sliding_couette_N1_2160cells.msh', None, ''),
    'L5-P01': ('L5/P01-dam-break', 'l5p01', 'dambreak_120x40.msh', None, ''),
    'L5-P02': ('L5/P02-rising-bubble', 'l5p02', 'bubble_box_40x80.msh', None, ''),
    'L5-P03': ('L5/P03-particle-settling', 'l5p03', 'box_1mm_10x10.msh', None, ''),
    'L5-P04': ('L5/P04-fluidised-bed', 'l5p04', 'column_60cells.msh', None, ''),
    'L6-P01': ('L6/P01-binary-diffusion', 'l6p01', 'mixing_channel_1000x40.msh', (0, 3, None, None), 'first 3 m of 50 m shown'),
    'L6-P02': ('L6/P02-t-junction', 'l6p02', 'tjunction_0.05m.msh', None, ''),
    'L6-P03': ('L6/P03-jet-mixing', 'l6p03', 'planejet_4800cells.msh', None, ''),
}

STRETCH = {'L3-P03': 3.0}
WALLS = [INK, '#5b6578', '#8a6d1d', '#2a9d8f', '#a33b3b', '#7a8699']
TYPE_COLOURS = {'wall': INK, 'velocity-inlet': '#1f5fa8', 'mass-flow-inlet': '#1f5fa8', 'pressure-inlet': '#1f5fa8',
                'pressure-outlet': '#d9661f', 'outflow': '#d9661f', 'symmetry': '#7a8699', 'axis': '#2a9d8f',
                'periodic': '#7b4fb0', 'shadow': '#7b4fb0', 'interface': '#c0398b', 'pressure-far-field': '#1f5fa8'}
EXTRA = ['#1f5fa8', '#d9661f', '#2a9d8f', '#c0398b', '#7b4fb0', '#8a6d1d', INK, '#7a8699']
DASHED = {'symmetry', 'axis', 'periodic', 'shadow', 'interface'}


def read_msh(path):
    txt = open(path).read()
    names = {int(i): (t, n) for i, t, n in re.findall(r'\(45 \((\d+) ([\w-]+) ([^\s)]+)\)', txt)}
    pts = []
    for m in re.finditer(r'\(10 \((\w+) (\w+) (\w+) 1 2\)\s*\(([^)]*)\)', txt):
        pts += [tuple(map(float, l.split()[:2])) for l in m.group(4).strip().splitlines()]
    faces = []  # (zone id, bc type code, [(n0, n1, c0, c1)])
    for m in re.finditer(r'\(13 \((\w+) (\w+) (\w+) (\w+) (\w+)\)\s*\(([^)]*)\)', txt):
        zid, btype = int(m.group(1), 16), int(m.group(4), 16)
        rows = []
        for line in m.group(6).strip().splitlines():
            v = [int(t, 16) for t in line.split()]
            if len(v) == 5: v = v[1:]   # mixed-type face sections carry a leading node count
            rows.append(v)
        faces.append((zid, btype, rows))
    cellzones = {}
    for m in re.finditer(r'\(12 \((\w+) (\w+) (\w+) (\w+) (\w+)\)', txt):
        zid, a, b = int(m.group(1), 16), int(m.group(2), 16), int(m.group(3), 16)
        if zid: cellzones[zid] = (a, b)
    return pts, faces, names, cellzones


def plot(pid):
    folder, prefix, mshname, window, note = PROBLEMS[pid]
    path = os.path.join(ROOT, 'cases', pid, 'fluent-meshes', mshname)
    pts, faces, names, cellzones = read_msh(path)
    solid_cells = []
    for zid, (a, b) in cellzones.items():
        if names.get(zid, ('', ''))[0] == 'solid': solid_cells.append((a, b))
    in_solid = lambda c: any(a <= c <= b for a, b in solid_cells)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if window:
        x0 = window[0] if window[0] is not None else x0; x1 = window[1] if window[1] is not None else x1
        y0 = window[2] if window[2] is not None else y0; y1 = window[3] if window[3] is not None else y1
    w, h = x1 - x0, y1 - y0
    aspect = (h / w if w else 1) * STRETCH.get(pid, 1)
    fw = 6.4
    fh = min(max(fw * aspect, 1.6), 6.4)
    fig, ax = plt.subplots(figsize=(fw, fh + 0.9))
    interior_f, interior_s, handles = [], [], []
    nb = 0
    ncells = sum(b - a + 1 for a, b in cellzones.values())
    for zid, btype, rows in faces:
        segs = [[pts[r[0] - 1], pts[r[1] - 1]] for r in rows]
        ztype, zname = names.get(zid, ('interior' if btype == 2 else 'boundary', f'zone{zid}'))
        if btype == 2 or ztype == 'interior':
            (interior_s if rows and in_solid(rows[0][2]) else interior_f).extend(segs)
            continue
        used = {hh.get_color() for hh in handles}
        if ztype == 'wall':
            col = next((c for c in WALLS if c not in used), INK)
        else:
            col = TYPE_COLOURS.get(ztype, EXTRA[nb % len(EXTRA)])
        k = 0
        while col in used and k < len(EXTRA):
            col = EXTRA[(nb + k) % len(EXTRA)]; k += 1
        nb += 1
        ls = (0, (4, 2)) if ztype in DASHED else '-'
        ax.add_collection(LineCollection(segs, colors=col, linewidths=2.4, linestyles=ls, zorder=3))
        handles.append(Line2D([], [], color=col, lw=2.4, ls=ls, label=f'{zname} ({ztype})'))
    many = len(interior_f) + len(interior_s) > 1500
    ax.add_collection(LineCollection(interior_f, colors='#9aa5b8', linewidths=0.35 if many else 0.6, zorder=1, rasterized=many))
    if interior_s:
        ax.add_collection(LineCollection(interior_s, colors='#b8936a', linewidths=0.35 if many else 0.6, zorder=1, rasterized=many))
        handles.append(Line2D([], [], color='#b8936a', lw=1.5, label='solid cell zone (interior faces)'))
    pad = 0.02 * max(w, h)
    ax.set_xlim(x0 - pad, x1 + pad); ax.set_ylim(y0 - pad, y1 + pad)
    ax.set_aspect(STRETCH.get(pid, 1) if 0.02 < aspect < 50 else 'auto'); ax.axis('off')
    t = f'{mshname}: {ncells:,} cells'
    if note: t += f' ({note})'
    ax.set_title(t, loc='left')
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=min(3, len(handles)), fontsize=8, handlelength=2.6)
    out = os.path.join(ROOT, 'src/content/problems', folder, 'fig', f'{prefix}-fluent-mesh.svg')
    fig.savefig(out, format='svg', bbox_inches='tight', metadata={'Date': None}, dpi=200)
    plt.close(fig)
    print('wrote', os.path.relpath(out, ROOT), f'{ncells} cells, zones:', ', '.join(hh.get_label() for hh in handles))


if __name__ == '__main__':
    for pid in (sys.argv[1:] or PROBLEMS):
        plot(pid)
