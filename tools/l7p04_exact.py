#!/usr/bin/env python3
"""L7-P04: exact answers for the piston in a closed tube, comparison with the runs, page data and figures.
Slow stroke: isentropic, p = p0 (V0/V)^gamma, T = T0 (V0/V)^(gamma-1), V = 1 - x_p; at rest after 0.05 s with V = V0/2.
Impulsive piston at u_p into air at rest: shock Mach Ms from u_p/a1 = 2/(g+1) (Ms - 1/Ms); p2/p1 = 1 + 2g/(g+1) (Ms^2 - 1);
rho2/rho1 = (g+1) Ms^2 / ((g-1) Ms^2 + 2); shock at x_s = Ms a1 t (from the piston's start), gas behind it moves at u_p.
Usage (repository root): python3 tools/l7p04_exact.py
"""
import gzip, math, os, re
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'src/content/problems/L7/P04-piston-layering')
G, P0, T0, M = 1.4, 1e5, 300.0, 28.96
R = 8314.46 / M; A1 = math.sqrt(G * R * T0); RHO0 = P0 / (R * T0)
UP, TS = 100.0, 0.0015
ms = (UP / A1 * (G + 1) / 2 + math.sqrt((UP / A1 * (G + 1) / 2) ** 2 + 4)) / 2
p2 = P0 * (1 + 2 * G / (G + 1) * (ms ** 2 - 1)); r2 = RHO0 * (G + 1) * ms ** 2 / ((G - 1) * ms ** 2 + 2); t2 = p2 / (r2 * R)
xs = ms * A1 * TS; xp = UP * TS
pslow, tslow = P0 * 2 ** G, T0 * 2 ** (G - 1)
EX = dict(a1=A1, Ms=ms, p2=p2, T2=t2, rho2=r2, x_shock=xs, x_piston=xp, p_slow=pslow, T_slow=tslow, mass=RHO0 * 1e-4)
num = lambda s: [float(x) for x in re.findall(r'[-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?', s)]
def series(path):
    return np.array([num(l) for l in open(path) if l.strip() and not l.startswith('#')])
def field(path):
    s = gzip.open(path, 'rt').read(); i = s.index('internalField'); j = s.index('(', s.index('\n', i)); k = s.index('\n)', j)
    body = s[j + 1:k].strip().splitlines()
    return np.array([num(l) for l in body])
def profile(fl, n):
    b = os.path.join(ROOT, 'cases/L7-P04/runs', fl, n)
    x = field(b + '/C_final.gz')[:, 0]; p = field(b + '/p_final.gz')[:, 0]; o = np.argsort(x); return x[o], p[o]
os.makedirs(PAGE + '/data', exist_ok=True); os.makedirs(PAGE + '/fig', exist_ok=True)
open(PAGE + '/data/exact.csv', 'w').write('quantity,value\n' + ''.join(f'{k},{v:.6g}\n' for k, v in EX.items()))
for k, v in EX.items(): print(f'{k} = {v:.6g}')
avail = lambda fl: os.path.isdir(os.path.join(ROOT, 'cases/L7-P04/runs', fl))
for fl in [f for f in ('esi-v2412', 'foundation-v13') if avail(f)]:
    rows = ['run,cells,piston_p_kPa,err_pct,plateau_p_kPa,err_pct,shock_x_m,err_mm,mass_change_ppm']
    for n, c in (('shockN1', 200), ('shockN2', 400), ('shockN4', 800)):
        b = os.path.join(ROOT, 'cases/L7-P04/runs', fl, n)
        if not os.path.isdir(b): continue
        pp = series(b + '/pistonFace.dat')[-1, 1]; ma = series(b + '/mass.dat')
        x, p = profile(fl, n); half = 0.5 * (P0 + p2)
        i = np.where((p[:-1] - half) * (p[1:] - half) <= 0)[0][-1]; xsh = x[i] + (half - p[i]) * (x[i + 1] - x[i]) / (p[i + 1] - p[i])
        plat = np.median(p[(x > xp + 0.05) & (x < xs - 0.05)])
        rows.append(f'{n},{c},{pp/1e3:.3f},{100*(pp-p2)/p2:.3f},{plat/1e3:.3f},{100*(plat-p2)/p2:.3f},{xsh:.4f},{1e3*(xsh-xs):.1f},{1e6*(ma[-1,1]-EX["mass"])/EX["mass"]:.2f}')
    open(f'{PAGE}/data/shock_{fl}.csv', 'w').write('\n'.join(rows) + '\n'); print('\n'.join(rows))
    rows = ['run,cells,mean_p_kPa,err_pct,mean_T_K,err_pct,mass_change_ppm']
    for n, c in (('slowN1', 200), ('slowN2', 400)):
        b = os.path.join(ROOT, 'cases/L7-P04/runs', fl, n)
        if not os.path.isdir(b): continue
        av = series(b + '/average.dat')[-1]; ma = series(b + '/mass.dat')
        rows.append(f'{n},{c},{av[1]/1e3:.3f},{100*(av[1]-pslow)/pslow:.4f},{av[2]:.3f},{100*(av[2]-tslow)/tslow:.4f},{1e6*(ma[-1,1]-EX["mass"])/EX["mass"]:.2f}')
    open(f'{PAGE}/data/slow_{fl}.csv', 'w').write('\n'.join(rows) + '\n'); print('\n'.join(rows))
plt.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans'})
fl = 'esi-v2412'
fig, ax = plt.subplots(figsize=(6.4, 3.8))
xe = [xp, xp, xs, xs, 1]; pe = [None, p2, p2, P0, P0]
ax.plot([xp, xs, xs, 1], [p2 / 1e3, p2 / 1e3, P0 / 1e3, P0 / 1e3], 'k-', lw=1.2, label='exact')
for n, lab, st in (('shockN1', '200 cells', ':'), ('shockN2', '400 cells', '--'), ('shockN4', '800 cells', '-')):
    if os.path.isdir(os.path.join(ROOT, 'cases/L7-P04/runs', fl, n)):
        x, p = profile(fl, n); ax.plot(x, p / 1e3, st, lw=1, label='ESI, ' + lab)
ax.set_xlabel('x  [m]'); ax.set_ylabel('p  [kPa]'); ax.set_xlim(0.1, 1); ax.legend(frameon=False); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p04-shock.svg'); plt.close(fig)
b = os.path.join(ROOT, 'cases/L7-P04/runs', fl, 'slowN1')
if os.path.isdir(b):
    av = series(b + '/average.dat'); pf = series(b + '/pistonFace.dat'); t = np.linspace(0, 0.06, 601)
    xpp = np.where(t < 0.05, 0.25 * (1 - np.cos(np.pi * t / 0.05)), 0.5)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(t * 1e3, P0 * (1 / (1 - xpp)) ** G / 1e3, 'k-', lw=1.2, label='isentropic, exact')
    ax.plot(av[::20, 0] * 1e3, av[::20, 1] / 1e3, 'o', ms=3, mfc='none', label='ESI, mean pressure')
    ax.plot(pf[:, 0] * 1e3, pf[:, 1] / 1e3, '-', lw=.6, alpha=.7, label='ESI, piston face')
    ax.set_xlabel('t  [ms]'); ax.set_ylabel('p  [kPa]'); ax.legend(frameon=False); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(PAGE + '/fig/l7p04-slow.svg')
