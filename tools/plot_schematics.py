"""Question-page schematics (geometry, boundary conditions, report locations) for the problems that had none.

Drawn from the dimensions in each problem's Given data table; no run data is used. Writes
src/content/problems/<L>/<P>/fig/<prefix>-schematic.svg. L1-P01, L1-P02 and L3-P02 have their own
schematics in tools/plot_p01.py, plot_p02.py and plot_l3p02.py.

Usage: python3 tools/plot_schematics.py [problem-id ...]
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch, Wedge

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, BLUE, ORANGE, INK, GREY, TEAL, RED = '#0f2f57', '#1f5fa8', '#d9661f', '#1d2433', '#4a5568', '#2a9d8f', '#b23a3a'
WATER, SOLIDC = '#cfe0f3', '#e8d9c4'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'svg.hashsalt': 'cfd-learning'})


def new(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    return fig, ax


def arrow(ax, a, b, col=BLUE, lw=1.8, ms=12):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=ms, color=col, lw=lw))


def dim(ax, a, b, text, off=(0, 0), rot=0, **kw):
    ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', color=GREY, lw=0.9))
    m = ((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1])
    ax.text(*m, text, ha='center', va='center', fontsize=8.5, color=GREY, rotation=rot,
            bbox=dict(fc='white', ec='none', pad=0.6), **kw)


def label(ax, x, y, t, col=INK, **kw):
    kw.setdefault('fontsize', 8.5)
    ax.text(x, y, t, color=col, **kw)


def wall(ax, xs, ys, col=INK, lw=2.2, ls='-'):
    ax.plot(xs, ys, color=col, lw=lw, ls=ls, solid_capstyle='butt')


def finish(fig, ax, folder, name, xlim, ylim, aspect='equal'):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect(aspect); ax.axis('off')
    out = os.path.join(ROOT, 'src/content/problems', folder, 'fig', name)
    fig.savefig(out, format='svg', bbox_inches='tight', metadata={'Date': None})
    plt.close(fig)
    print('wrote', os.path.relpath(out, ROOT))


def profile_arrows(ax, x, ys, us, scale, col=BLUE):
    for y, u in zip(ys, us):
        if u > 1e-9: arrow(ax, (x, y), (x + scale * u, y), col=col, lw=1.2, ms=8)


def l1p03():
    fig, ax = new(7.2, 2.4)
    L, R = 15, 0.5; s = 1.6  # radial stretch for readability
    wall(ax, [0, L], [R * s, R * s]); wall(ax, [0, L], [-R * s, -R * s])
    ax.plot([-0.6, L + 0.4], [0, 0], color=TEAL, lw=1, ls='-.')
    label(ax, L + 0.5, 0, 'axis', TEAL, va='center')
    for y in np.linspace(-0.6, 0.6, 5) * s: arrow(ax, (-1.4, y), (-0.2, y))
    label(ax, -0.8, R * s + 0.25, 'inlet: Ū = 1 m/s uniform', BLUE, ha='left')
    label(ax, L, R * s + 0.25, 'outlet: p = 0', ORANGE, ha='right')
    wall(ax, [L, L], [-R * s, R * s], ORANGE, 2.5)
    label(ax, L * 0.62, R * s + 0.25, 'wall: no slip', ha='center')
    ys = np.linspace(-R, R, 9); us = 2 * (1 - (ys / R) ** 2)
    for xs in (9, 13):
        ax.plot([xs, xs], [-R * s, R * s], color=BLUE, ls='--', lw=1)
        label(ax, xs, -R * s - 0.3, f'x = {xs} m', BLUE, ha='center', va='top')
    profile_arrows(ax, 4.5, ys * s, us, 0.7, col=GREY)
    label(ax, 4.5, -R * s - 0.3, 'developed: u = 2Ū(1 − r²/R²)', GREY, ha='left', va='top')
    dim(ax, (L + 1.6, -R * s), (L + 1.6, R * s), 'D = 1 m', rot=90)
    dim(ax, (0, -R * s - 1.1), (L, -R * s - 1.1), 'L = 15 m')
    label(ax, 0, R * s + 0.8, 'Axisymmetric: model only 0 ≤ r ≤ R (radius drawn ×1.6)', GREY, fontsize=8)
    finish(fig, ax, 'L1/P03-laminar-pipe', 'p03-schematic.svg', (-1.8, L + 2.2), (-R * s - 1.5, R * s + 1.1), 'auto')


def l1p04():
    fig, ax = new(6.6, 2.6)
    wall(ax, [-0.25, 0], [0, 0], GREY, 1.6, '--'); wall(ax, [0, 1], [0, 0], INK, 3)
    ax.add_patch(Rectangle((-0.25, 0), 1.25, 0.3, fill=False, ec='#9aa5b8', lw=1, ls=':'))
    for y in np.linspace(0.04, 0.26, 5): arrow(ax, (-0.42, y), (-0.27, y))
    label(ax, -0.43, 0.32, 'inlet: U = 1 m/s', BLUE)
    label(ax, -0.125, -0.025, 'symmetry', GREY, ha='center', va='top')
    label(ax, 0.5, -0.025, 'plate: no slip, Re_L = 10 000', INK, ha='center', va='top')
    label(ax, 0.375, 0.315, 'top: open (pressure outlet or symmetry)', ORANGE, ha='center', va='bottom')
    label(ax, 1.01, 0.15, 'outlet\np = 0', ORANGE, va='center')
    x = np.linspace(0.002, 1, 200); d = 5 * x / np.sqrt(1e4 * x)
    ax.plot(x, d, color=BLUE, lw=1, ls='--'); label(ax, 0.42, 0.075, 'δ99 ≈ 5x/√Re_x (Blasius)', BLUE, fontsize=8)
    ax.plot(0, 0, 'o', color=INK, ms=3); label(ax, 0.01, 0.012, 'leading edge (0, 0)', GREY, fontsize=7.5)
    dim(ax, (0, -0.09), (1, -0.09), 'L = 1 m'); dim(ax, (-0.25, -0.09), (0, -0.09), '0.25 m')
    dim(ax, (1.17, 0), (1.17, 0.3), '0.3 m', rot=90)
    finish(fig, ax, 'L1/P04-flat-plate', 'p04-schematic.svg', (-0.45, 1.24), (-0.13, 0.36))


def l2p02():
    fig, ax = new(5.6, 3.4)
    wall(ax, [0, 3], [0, 0], INK, 3); wall(ax, [0, 3], [2, 2], INK, 3)
    ax.plot([0, 3], [1, 1], color=GREY, ls='--', lw=1.2)
    ax.add_patch(Rectangle((0.3, 0), 0.4, 1, fc='#e3e7ee', ec=NAVY, lw=1.2))
    label(ax, 0.75, 0.5, 'modelled:\nperiodic half channel\n0 ≤ y ≤ h', NAVY, va='center', fontsize=8)
    y = np.linspace(0, 2, 41); u = (1 - np.abs(y - 1)) ** (1 / 7)
    ax.plot(2.0 + 0.7 * u, y, color=BLUE, lw=1.4); ax.plot([2, 2], [0, 2], color=BLUE, lw=0.8)
    for yy in np.linspace(0.1, 1.9, 7): arrow(ax, (2, yy), (2 + 0.7 * (1 - abs(yy - 1)) ** (1 / 7), yy), BLUE, 1, 7)
    label(ax, 2.75, 1.55, 'Ub =\n17.5448 m/s', BLUE, fontsize=8)
    label(ax, 1.5, -0.12, 'wall: no slip', INK, ha='center', va='top'); label(ax, 1.5, 2.12, 'wall: no slip', INK, ha='center')
    label(ax, 3.05, 1, 'symmetry y = h', GREY, va='center')
    dim(ax, (-0.15, 0), (-0.15, 1), 'h = 1 m', rot=90); dim(ax, (-0.15, 1), (-0.15, 2), 'h', rot=90)
    label(ax, 0, -0.45, 'Reτ = 392.24 (DNS), Ub·2h/ν = 13 764', GREY)
    finish(fig, ax, 'L2/P02-turbulent-channel', 'l2p02-schematic.svg', (-0.4, 4.0), (-0.6, 2.35))


def l3p01():
    fig, ax = new(7.2, 2.4)
    L, R, s = 40, 0.5, 4
    wall(ax, [0, L], [R * s, R * s], RED, 3); wall(ax, [0, L], [-R * s, -R * s], RED, 3)
    ax.plot([-1, L + 1], [0, 0], color=TEAL, lw=1, ls='-.'); label(ax, L + 1.3, 0.25, 'axis', TEAL, va='bottom')
    ys = np.linspace(-R, R, 9); us = 2 * (1 - (ys / R) ** 2)
    profile_arrows(ax, -2.6, ys * s, us, 1.0)
    label(ax, -3, R * s + 0.5, 'inlet: developed u, T = 0 °C', BLUE)
    label(ax, L / 2, -R * s - 0.35, 'heated wall: case A T_w = 1 °C, case B q″ = 0.01 W/m²', RED, ha='center', va='top')
    wall(ax, [L, L], [-R * s, R * s], ORANGE, 2.5); label(ax, L + 0.3, R * s + 0.5, 'outlet', ORANGE, ha='right')
    dim(ax, (0, -R * s - 1.5), (L, -R * s - 1.5), 'heated length 40 m (Pe = 100)')
    dim(ax, (L + 3.6, -R * s), (L + 3.6, R * s), 'D = 1 m', rot=90)
    label(ax, 0, -R * s - 2.4, 'Axisymmetric: model 0 ≤ r ≤ R (radius drawn ×4). Report local Nu(x) and the developed Nu.', GREY, fontsize=8)
    finish(fig, ax, 'L3/P01-heated-pipe', 'l3p01-schematic.svg', (-4, L + 5), (-R * s - 2.8, R * s + 1.1), 'auto')


def l3p03():
    fig, ax = new(7.0, 2.6)
    H, t, L = 10, 2, 100  # drawn in mm; length compressed
    ax.add_patch(Rectangle((0, t / 2), L, H, fc=WATER, ec='none'))
    ax.add_patch(Rectangle((0, -t / 2 - H), L, H, fc=WATER, ec='none'))
    ax.add_patch(Rectangle((0, -t / 2), L, t, fc=SOLIDC, ec=INK, lw=1))
    wall(ax, [0, L], [t / 2 + H] * 2); wall(ax, [0, L], [-t / 2 - H] * 2)
    for y in np.linspace(t / 2 + 2, t / 2 + H - 2, 3): arrow(ax, (-12, y), (-2, y), RED)
    for y in np.linspace(-t / 2 - H + 2, -t / 2 - 2, 3): arrow(ax, (L + 12, y), (L + 2, y), BLUE)
    label(ax, -13, t / 2 + H + 1.5, 'A (hot) in: 350 K, 1 mm/s', RED)
    label(ax, L + 13, -t / 2 - H - 1.5, 'B (cold) in: 300 K, 1 mm/s', BLUE, ha='right', va='top')
    label(ax, L + 2, t / 2 + H / 2, 'A out', RED, va='center'); label(ax, -2, -t / 2 - H / 2, 'B out', BLUE, ha='right', va='center')
    label(ax, L / 2, 0, 'steel wall: t = 2 mm, k = 15 W/(m K)', INK, ha='center', va='center', fontsize=7.5)
    label(ax, L / 2, t / 2 + H + 1.5, 'outer walls adiabatic', GREY, ha='center')
    label(ax, L / 2, t / 2 + H / 2, 'water, H = 10 mm', NAVY, ha='center', va='center')
    label(ax, L / 2, -t / 2 - H / 2, 'water, H = 10 mm', NAVY, ha='center', va='center')
    dim(ax, (0, -t / 2 - H - 6), (L, -t / 2 - H - 6), 'L = 1 m (length not to scale)')
    finish(fig, ax, 'L3/P03-counterflow-exchanger', 'l3p03-schematic.svg', (-16, L + 16), (-t / 2 - H - 9, t / 2 + H + 4), 'auto')


def l3p05():
    fig, ax = new(4.2, 4.2)
    wall(ax, [0, 1], [0, 0], RED, 5); wall(ax, [0, 0, 1, 1], [0, 1, 1, 0], BLUE, 3)
    label(ax, 0.5, -0.05, 'bottom: 1000 K, ε = 1', RED, ha='center', va='top')
    label(ax, 0.5, 1.04, 'top: 300 K, ε = 1', BLUE, ha='center')
    label(ax, -0.05, 0.5, 'side: 300 K', BLUE, rotation=90, ha='right', va='center')
    label(ax, 1.05, 0.5, 'side: 300 K', BLUE, rotation=270, ha='left', va='center')
    for xx in (0.25, 0.5, 0.75):
        for ang in (60, 90, 120):
            a = np.radians(ang); arrow(ax, (xx, 0.03), (xx + 0.18 * np.cos(a), 0.03 + 0.18 * np.sin(a)), ORANGE, 0.9, 7)
    label(ax, 0.5, 0.55, 'transparent medium\n(absorption 0)', GREY, ha='center', va='center')
    label(ax, 0.5, 0.33, 'report: net flux q on each wall', NAVY, ha='center', fontsize=8)
    dim(ax, (0, -0.17), (1, -0.17), '1 m')
    finish(fig, ax, 'L3/P05-radiation-enclosure', 'l3p05-schematic.svg', (-0.15, 1.15), (-0.24, 1.12))


def l4p01():
    fig, ax = new(7.0, 2.0)
    wall(ax, [0, 2.2], [0, 0]); wall(ax, [0, 2.2], [0.41, 0.41])
    ax.add_patch(Circle((0.2, 0.2), 0.05, fc='#e3e7ee', ec=INK, lw=1.8))
    y = np.linspace(0, 0.41, 9); u = 4 * 1.5 * y * (0.41 - y) / 0.41 ** 2
    ax.plot(-0.02 - 0.0 + 0.08 * u - 0.12, y, color=BLUE, lw=1)
    profile_arrows(ax, -0.14, y, u, 0.08)
    label(ax, -0.15, 0.45, 'inlet: parabolic, Um = 1.5 m/s', BLUE)
    wall(ax, [2.2, 2.2], [0, 0.41], ORANGE, 2.5); label(ax, 2.21, 0.45, 'outlet', ORANGE, ha='right')
    label(ax, 1.2, -0.03, 'walls: no slip', INK, ha='center', va='top')
    label(ax, 0.27, 0.27, 'cylinder D = 0.1 m\ncentre (0.2, 0.2)', INK, fontsize=7.5)
    dim(ax, (0, -0.12), (2.2, -0.12), '2.2 m'); dim(ax, (2.3, 0), (2.3, 0.41), '0.41 m', rot=90)
    finish(fig, ax, 'L4/P01-cylinder-re100', 'l4p01-schematic.svg', (-0.2, 2.4), (-0.17, 0.5))


def l4p02():
    fig, ax = new(6.4, 2.0)
    ax.add_patch(Rectangle((0, 0), 0.5, 0.1, fc='#c9d6ea', ec=INK, lw=1.5))
    ax.add_patch(Rectangle((0.5, 0), 0.5, 0.1, fc='#eef2f8', ec=INK, lw=1.5))
    wall(ax, [0.5, 0.5], [-0.01, 0.11], ORANGE, 2.5)
    label(ax, 0.25, 0.05, 'ρ = 1, p = 1, u = 0', NAVY, ha='center', va='center')
    label(ax, 0.75, 0.05, 'ρ = 0.125, p = 0.1, u = 0', NAVY, ha='center', va='center')
    label(ax, 0.5, 0.125, 'diaphragm x = 0.5 m, removed at t = 0', ORANGE, ha='center')
    label(ax, 0.5, -0.03, 'ideal gas γ = 1.4, inviscid; report ρ, u, p at t = 0.2 s', GREY, ha='center', va='top')
    dim(ax, (0, -0.1), (1, -0.1), '1 m')
    finish(fig, ax, 'L4/P02-sod-shock-tube', 'l4p02-schematic.svg', (-0.03, 1.03), (-0.14, 0.15))


def l4p03():
    fig, ax = new(5.4, 4.0)
    th = np.radians(10); xr = 1.5; yr = xr * np.tan(th)
    ax.add_patch(Polygon([(0, 0), (xr, yr), (xr, -0.05), (0, -0.05)], fc='#e3e7ee', ec='none'))
    wall(ax, [-0.5, 0], [0, 0], GREY, 1.6, '--'); wall(ax, [0, xr], [0, yr], INK, 3)
    beta = np.radians(39.3139)  # oblique-shock angle for M 2, 10 deg (tools/oblique_shock.py)
    ax.plot([0, 1.5], [0, 1.5 * np.tan(beta)], color=RED, lw=1.6, ls='--')
    label(ax, 0.75, 0.75, 'shock β ≈ 39.3°', RED, rotation=33)
    for y in (0.3, 0.7, 1.1): arrow(ax, (-0.75, y), (-0.52, y))
    label(ax, -0.8, 1.38, 'inlet: M = 2, p = 1, T = 1', BLUE)
    wall(ax, [-0.5, 1.5], [1.5, 1.5], GREY, 1.4, '--'); label(ax, 0.5, 1.53, 'top: symmetry', GREY, ha='center')
    wall(ax, [1.5, 1.5], [yr, 1.5], ORANGE, 2.5); label(ax, 1.53, 0.8, 'outlet', ORANGE, va='center')
    label(ax, -0.25, -0.03, 'run-in (symmetry)', GREY, ha='center', va='top', fontsize=7.5)
    label(ax, 0.9, 0.08, 'ramp θ = 10° (slip wall)', INK, rotation=10)
    dim(ax, (-0.5, -0.17), (0, -0.17), '0.5 m'); dim(ax, (0, -0.17), (1.5, -0.17), '1.5 m')
    finish(fig, ax, 'L4/P03-supersonic-wedge', 'l4p03-schematic.svg', (-0.85, 1.75), (-0.25, 1.62))


def annulus(ax, inner_col, outer_col):
    ax.add_patch(Wedge((0, 0), 1, 0, 360, width=0.5, fc='#eef2f8', ec='none'))
    ax.add_patch(Circle((0, 0), 1, fill=False, ec=outer_col, lw=2.5)); ax.add_patch(Circle((0, 0), 0.5, fill=False, ec=inner_col, lw=2.5))
    ax.add_patch(FancyArrowPatch((0.36, -0.36), (0.36, 0.36), connectionstyle='arc3,rad=0.5', arrowstyle='-|>', mutation_scale=12, color=ORANGE, lw=1.6))
    label(ax, 0.05, -0.2, 'Ω = 1 rad/s\n(CCW)', ORANGE, ha='center', va='center', fontsize=8)
    dim(ax, (0, 0), (0.5 * np.cos(2.4), 0.5 * np.sin(2.4)), '')
    label(ax, -0.3, 0.36, 'R₁ = 0.5', GREY, fontsize=8, ha='right')
    ax.annotate('', (0, 0), (np.cos(-2.2), np.sin(-2.2)), arrowprops=dict(arrowstyle='<->', color=GREY, lw=0.9))
    label(ax, -0.5, -0.5, 'R₂ = 1', GREY, fontsize=8)


def l4p04():
    fig, ax = new(4.2, 4.2)
    annulus(ax, ORANGE, INK)
    label(ax, 0, 1.06, 'outer wall: at rest, no slip', INK, ha='center')
    label(ax, 0, -1.08, 'inner wall rotates; Re = 5; report u_θ(r) and torque', GREY, ha='center', va='top', fontsize=8)
    finish(fig, ax, 'L4/P04-taylor-couette', 'l4p04-schematic.svg', (-1.25, 1.25), (-1.25, 1.2))


def l4p05():
    fig, ax = new(4.2, 4.2)
    annulus(ax, ORANGE, INK)
    ax.add_patch(Circle((0, 0), 0.75, fill=False, ec='#c0398b', lw=1.8, ls='--'))
    label(ax, 0.55, 0.56, 'sliding interface\nr = 0.75', '#c0398b', fontsize=8)
    label(ax, 0, 1.06, 'outer wall: at rest; outer ring of cells fixed', INK, ha='center', fontsize=8)
    label(ax, 0, -1.08, 'inner ring of cells rotates at Ω; start from rest', GREY, ha='center', va='top', fontsize=8)
    finish(fig, ax, 'L4/P05-sliding-mesh', 'l4p05-schematic.svg', (-1.25, 1.25), (-1.25, 1.2))


def l5p01():
    a = 1
    fig, ax = new(6.0, 2.6)
    ax.add_patch(Rectangle((0, 0), a, a, fc=WATER, ec=BLUE, lw=1.2))
    wall(ax, [0, 0, 6 * a, 6 * a], [2 * a, 0, 0, 2 * a])
    wall(ax, [0, 6 * a], [2 * a, 2 * a], ORANGE, 1.6, '--')
    label(ax, 3 * a, 2.05 * a, 'top: open to atmosphere', ORANGE, ha='center')
    label(ax, a / 2, a / 2, 'water\na × a', NAVY, ha='center', va='center')
    label(ax, 3.5 * a, 1.0 * a, 'air', GREY, ha='center')
    arrow(ax, (a + 0.1, 0.25), (a + 0.8, 0.25), BLUE)
    label(ax, a + 0.85, 0.25, 'front z(t)', BLUE, va='center')
    arrow(ax, (5.5 * a, 1.6 * a), (5.5 * a, 1.1 * a), GREY); label(ax, 5.55 * a, 1.35 * a, 'g', GREY)
    label(ax, 3 * a, -0.08, 'walls and floor: no slip', INK, ha='center', va='top')
    dim(ax, (0, -0.45), (6 * a, -0.45), '6a (a = 57.15 mm)'); dim(ax, (6.3 * a, 0), (6.3 * a, 2 * a), '2a', rot=90)
    finish(fig, ax, 'L5/P01-dam-break', 'l5p01-schematic.svg', (-0.2, 6.6), (-0.6, 2.25))


def l5p02():
    fig, ax = new(3.0, 5.0)
    ax.add_patch(Rectangle((0, 0), 1, 2, fc=WATER, ec='none'))
    wall(ax, [0, 1], [0, 0]); wall(ax, [0, 1], [2, 2])
    wall(ax, [0, 0], [0, 2], GREY, 1.6, '--'); wall(ax, [1, 1], [0, 2], GREY, 1.6, '--')
    ax.add_patch(Circle((0.5, 0.5), 0.25, fc='white', ec=BLUE, lw=1.6))
    label(ax, 0.5, 0.5, 'bubble\nρ = 100, μ = 1', BLUE, ha='center', va='center', fontsize=7.5)
    label(ax, 0.5, 1.4, 'liquid\nρ = 1000\nμ = 10', NAVY, ha='center', va='center', fontsize=8)
    label(ax, 0.5, 2.04, 'no slip', INK, ha='center'); label(ax, 0.5, -0.04, 'no slip', INK, ha='center', va='top')
    label(ax, -0.04, 1, 'free slip', GREY, rotation=90, ha='right', va='center'); label(ax, 1.04, 1, 'free slip', GREY, rotation=270, va='center')
    arrow(ax, (0.88, 1.9), (0.88, 1.65), GREY); label(ax, 0.82, 1.78, 'g = 0.98', GREY, ha='right', fontsize=7.5)
    label(ax, 0.5, 0.18, 'r = 0.25, centre (0.5, 0.5)', GREY, ha='center', fontsize=7)
    dim(ax, (0, -0.2), (1, -0.2), '1'); dim(ax, (1.25, 0), (1.25, 2), '2', rot=90)
    label(ax, 0.5, -0.33, 'σ = 24.5; Re = 35, Eo = 10; t = 0 to 3', GREY, ha='center', va='top', fontsize=7.5)
    finish(fig, ax, 'L5/P02-rising-bubble', 'l5p02-schematic.svg', (-0.25, 1.35), (-0.45, 2.15))


def l5p03():
    fig, ax = new(3.8, 3.6)
    ax.add_patch(Rectangle((0, 0), 1, 1, fc=WATER, ec=GREY, lw=1, ls=':'))
    ax.add_patch(Circle((0.5, 0.7), 0.05, fc='#8a6d1d', ec=INK))
    arrow(ax, (0.5, 0.62), (0.5, 0.35), RED); label(ax, 0.54, 0.47, 'gravity − buoyancy', RED, fontsize=8)
    arrow(ax, (0.42, 0.62), (0.42, 0.78), BLUE, 1.4, 9); label(ax, 0.38, 0.78, 'drag', BLUE, ha='right', fontsize=8)
    label(ax, 0.5, 0.9, 'particle d = 10 µm, ρp = 2500 kg/m³,\nreleased at rest', INK, ha='center', fontsize=7.5)
    label(ax, 0.5, 0.12, 'still water ρ = 1000, μ = 1e-3\n(one-way coupling)', NAVY, ha='center', fontsize=7.5)
    label(ax, 0.5, -0.05, 'report v(t) and the terminal velocity', GREY, ha='center', va='top', fontsize=8)
    finish(fig, ax, 'L5/P03-particle-settling', 'l5p03-schematic.svg', (-0.05, 1.05), (-0.12, 1.02))


def l5p04():
    fig, ax = new(3.0, 5.2)
    w, Ht = 0.05, 0.6
    ax.add_patch(Rectangle((0, 0), w, 0.2, fc=SOLIDC, ec='none', hatch='..'))
    ax.add_patch(Rectangle((0, 0.2), w, Ht - 0.2, fc=WATER, ec='none'))
    wall(ax, [0, 0], [0, Ht], GREY, 1.6, '--'); wall(ax, [w, w], [0, Ht], GREY, 1.6, '--')
    wall(ax, [0, w], [Ht, Ht], ORANGE, 2.5); wall(ax, [0, w], [0, 0], BLUE, 2.5)
    for xx in (0.012, 0.025, 0.038): arrow(ax, (xx, -0.08), (xx, -0.01), BLUE, 1.4, 9)
    label(ax, w / 2, -0.09, 'inlet: water U₀ = 0.04 m/s', BLUE, ha='center', va='top', fontsize=8)
    label(ax, w / 2, Ht + 0.01, 'outlet', ORANGE, ha='center')
    label(ax, w + 0.008, 0.1, 'packed bed 0.2 m\nαd = 0.6, d = 1 mm\nρd = 2500', INK, va='center', fontsize=7.5)
    label(ax, w + 0.008, 0.4, 'water\nside walls: frictionless', NAVY, va='center', fontsize=7.5)
    dim(ax, (-0.012, 0), (-0.012, Ht), '0.6 m', rot=90); dim(ax, (0, Ht + 0.05), (w, Ht + 0.05), '0.05 m')
    finish(fig, ax, 'L5/P04-fluidised-bed', 'l5p04-schematic.svg', (-0.03, 0.12), (-0.16, Ht + 0.08))


def l6p01():
    fig, ax = new(7.0, 2.0)
    L = 10  # drawn length (compressed from 50)
    ax.add_patch(Rectangle((0, 0), L, 0.5, fc='#f3d9c7', ec='none'))
    x = np.linspace(0, L, 100)
    ax.fill_between(x, 0, 1, color='#f3d9c7', alpha=np.clip(0.0, 0, 1))
    wall(ax, [0, L], [0, 0]); wall(ax, [0, L], [1, 1])
    for y in (0.25, 0.75): arrow(ax, (-0.9, y), (-0.1, y))
    label(ax, -1.0, 1.08, 'inlet: U = 1 m/s; Y_A = 1 (y < 0.5), 0 (y > 0.5)', BLUE)
    label(ax, 0.3, 0.25, 'Y_A = 1', ORANGE, va='center'); label(ax, 0.3, 0.75, 'Y_A = 0', GREY, va='center')
    label(ax, L / 2, -0.06, 'walls: no flux of A; plug flow U = 1 everywhere', INK, ha='center', va='top')
    wall(ax, [L, L], [0, 1], ORANGE, 2.5); label(ax, L + 0.1, 0.5, 'outlet', ORANGE, va='center')
    dim(ax, (0, -0.42), (L, -0.42), '50 m (not to scale), D = 0.01 m²/s, Pe = 100')
    dim(ax, (L + 1.1, 0), (L + 1.1, 1), 'H = 1 m', rot=90)
    finish(fig, ax, 'L6/P01-binary-diffusion', 'l6p01-schematic.svg', (-1.2, L + 1.6), (-0.55, 1.25), 'auto')


def l6p02():
    fig, ax = new(6.6, 2.8)
    pts = [(-3, 0), (0, 0), (0, -2), (0.5, -2), (0.5, 0), (6, 0), (6, 1), (-3, 1)]
    ax.add_patch(Polygon(pts, fc='#eef2f8', ec='none'))
    wall(ax, [-3, 0, 0], [0, 0, -2]); wall(ax, [0.5, 0.5, 6], [-2, 0, 0]); wall(ax, [-3, 6], [1, 1])
    wall(ax, [-3, -3], [0, 1], BLUE, 2.5); wall(ax, [0, 0.5], [-2, -2], RED, 2.5); wall(ax, [6, 6], [0, 1], ORANGE, 2.5)
    for y in (0.25, 0.5, 0.75): arrow(ax, (-3.8, y), (-3.1, y))
    for x in (0.15, 0.35): arrow(ax, (x, -2.7), (x, -2.1), RED)
    label(ax, -3.9, 1.12, 'main inlet: 1 m/s, Y_A = 0', BLUE)
    label(ax, 0.6, -2.4, 'branch inlet: 1 m/s, Y_A = 1', RED, va='center')
    label(ax, 6.1, 0.5, 'outlet\np = 0', ORANGE, va='center')
    label(ax, 3, 1.1, 'walls: no slip, no flux of A', INK, ha='center')
    dim(ax, (-3, -0.3), (0, -0.3), '3 m'); dim(ax, (0.5, -0.3), (6, -0.3), '5.5 m')
    dim(ax, (-0.25, -2), (-0.25, 0), '2 m', rot=90); label(ax, 0.25, -1.0, '0.5 m', GREY, ha='center', rotation=90, fontsize=7.5)
    label(ax, 1.5, -1.3, 'ν = 0.02 (Re = 50), D = 0.002 (Sc = 10)', GREY, fontsize=8)
    finish(fig, ax, 'L6/P02-t-junction', 'l6p02-schematic.svg', (-4.0, 7.0), (-2.85, 1.35))


def l6p03():
    fig, ax = new(6.6, 3.0)
    K, nu = 1.0, 0.01
    B = (K / (48 * nu ** 2)) ** (1 / 3)
    ax.add_patch(Rectangle((10, 0), 60, 20, fc='#f7f8fb', ec='none'))
    wall(ax, [10, 70], [0, 0], GREY, 1.6, '--'); label(ax, 40, -0.6, 'axis: symmetry', GREY, ha='center', va='top')
    wall(ax, [10, 70], [20, 20], ORANGE, 2, '--'); label(ax, 40, 20.4, 'top: open, p = 0', ORANGE, ha='center')
    wall(ax, [70, 70], [0, 20], ORANGE, 2.5); label(ax, 70.6, 10, 'outlet\np = 0', ORANGE, va='center')
    wall(ax, [10, 10], [0, 20], BLUE, 2.5)
    for x0 in (10, 30, 60):
        y = np.linspace(0, 20, 80); u = (3 * K ** 2 / (32 * nu * x0)) ** (1 / 3) / np.cosh(B * y / x0 ** (2 / 3)) ** 2
        ax.plot(x0 + 6 * u, y, color=BLUE if x0 == 10 else NAVY, lw=1.3)
    xs = np.linspace(10, 70, 100); bh = 0.6059 * xs ** (2 / 3) / B * 1.0
    ax.plot(xs, bh * 0 + 2 * bh, color=GREY, lw=0.8, ls=':')
    label(ax, 9.5, 23.2, 'inlet x = 10 m: exact Bickley u, v and tracers c₁ (Sc 1), c₂ (Sc 2)', BLUE, fontsize=8)
    label(ax, 31, 7.5, 'u(y) spreads as x^(2/3),\ncentreline u ∝ x^(−1/3)', NAVY, fontsize=8)
    dim(ax, (10, -3.4), (70, -3.4), 'x = 10 to 70 m'); dim(ax, (74.5, 0), (74.5, 20), '20 m', rot=90)
    finish(fig, ax, 'L6/P03-jet-mixing', 'l6p03-schematic.svg', (8, 77), (-4.5, 25), 'auto')


FUNCS = {'L1-P03': l1p03, 'L1-P04': l1p04, 'L2-P02': l2p02, 'L3-P01': l3p01, 'L3-P03': l3p03, 'L3-P05': l3p05,
         'L4-P01': l4p01, 'L4-P02': l4p02, 'L4-P03': l4p03, 'L4-P04': l4p04, 'L4-P05': l4p05, 'L5-P01': l5p01,
         'L5-P02': l5p02, 'L5-P03': l5p03, 'L5-P04': l5p04, 'L6-P01': l6p01, 'L6-P02': l6p02, 'L6-P03': l6p03}

if __name__ == '__main__':
    for pid in (sys.argv[1:] or FUNCS):
        FUNCS[pid]()
