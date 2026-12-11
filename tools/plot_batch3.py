#!/usr/bin/env python3
"""L1-P05, L1-P06, L3-P06: read the run fields (cases/<id>/runs/<tag>/<run>/fields.tar.gz), compare with the exact
solutions of tools/batch3_exact.py, write data/run_<tag>.csv and the figures. Needs numpy, scipy, matplotlib.
Wall gradients use the second-order one-sided difference with the wall value: f'(0) = (-8 f_w + 9 f_1 - f_2) / (3 h).
Usage (repository root): python3 tools/plot_batch3.py [esi-v2606]"""
import os, re, sys, tarfile, math, csv
import numpy as np
from scipy.special import erfc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_p01 import plt, NAVY, BLUE, ORANGE, INK
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = sys.argv[1] if len(sys.argv) > 1 else 'esi-v2606'
SHADES = ['#9ec3e6', '#4f8fcf', '#0f2f57', '#f47230']

def fields(id_, run):
    """{time: cell values (first component for vectors), ordered from the wall upwards}"""
    p = os.path.join(ROOT, 'cases', id_, 'runs', TAG, run, 'fields.tar.gz')
    out = {}
    with tarfile.open(p) as tf:
        for m in tf.getmembers():
            if not m.isfile(): continue
            t = float(m.name.split('/')[0]); s = tf.extractfile(m).read().decode()
            i = s.index('internalField'); seg = s[i:s.index(';', i)]
            if 'nonuniform' not in seg:
                v = re.search(r'uniform\s+\(?\s*([-0-9.eE+]+)', seg).group(1); out[t] = float(v); continue
            mm = re.search(r'List<(\w+)>\s*(\d+)\s*\(', s[i:]); j = i + mm.end(); n = int(mm.group(2))
            if mm.group(1) == 'vector':
                vals = re.findall(r'\(\s*([-0-9.eE+]+)\s+[-0-9.eE+]+\s+[-0-9.eE+]+\s*\)', s[j:j + 60 * n + 100])[:n]
            else:
                vals = s[j:].split(')')[0].split()[:n]
            out[t] = np.array([float(v) for v in vals])
    return out

def runs(id_):
    d = os.path.join(ROOT, 'cases', id_, 'runs', TAG)
    return sorted(os.listdir(d)) if os.path.isdir(d) else []

def interp(arr, H, y):
    ny = len(arr); yc = (np.arange(ny) + 0.5) * H / ny
    return float(np.interp(y, yc, arr))

def wallgrad(arr, H, fw):
    h = H / len(arr); return (-8 * fw + 9 * arr[0] - arr[1]) / (3 * h)

def savecsv(rel, rows, keys):
    p = os.path.join(ROOT, 'src/content/problems', rel, 'data', f'run_{TAG}.csv')
    with open(p, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['run'] + keys)
        for r in rows: w.writerow([r['run']] + [f'{r[k]:.6g}' for k in keys])
    print('wrote', os.path.relpath(p, ROOT))

def fig(rel, name):
    p = os.path.join(ROOT, 'src/content/problems', rel, 'fig', name); os.makedirs(os.path.dirname(p), exist_ok=True)
    plt.savefig(p); plt.close(); print('wrote', os.path.relpath(p, ROOT))

# ---------------- L1-P05 ----------------
def p05():
    rel, nu, mu = 'L1/P05-impulsive-plate', 0.01, 0.01
    ex = lambda y, t: erfc(y / (2 * math.sqrt(nu * t)))
    rows = []; store = {}
    for r in runs('L1-P05'):
        F = fields('L1-P05', r); store[r] = F; ny = len(F[1.0])
        tau = {t: -mu * wallgrad(F[t], 1.0, 1.0) for t in F if t > 0}
        rows.append(dict(run=r, ny=ny, u01_t1=interp(F[1.0], 1, 0.1), u02_t1=interp(F[1.0], 1, 0.2), u01_t2=interp(F[2.0], 1, 0.1),
                         tau_t1=tau[1.0], tau_t025=tau[0.25]))
    keys = ['ny', 'u01_t1', 'u02_t1', 'u01_t2', 'tau_t1', 'tau_t025']
    rows.append(dict(run='exact', ny=0, u01_t1=ex(0.1, 1), u02_t1=ex(0.2, 1), u01_t2=ex(0.1, 2), tau_t1=mu / math.sqrt(math.pi * nu), tau_t025=mu / math.sqrt(math.pi * nu * 0.25)))
    savecsv(rel, rows, keys)
    best = 'ny200_dt0.0125' if 'ny200_dt0.0125' in store else sorted(store)[-1]
    F = store[best]; y = np.linspace(0, 0.8, 400)
    plt.figure(figsize=(6.4, 4.2))
    for k, t in enumerate((0.25, 0.5, 1.0, 2.0)):
        plt.plot(ex(y, t), y, color=SHADES[k], lw=1.6, label=f'exact, t = {t:g} s')
        ny = len(F[t]); yc = (np.arange(ny) + 0.5) / ny; sel = yc <= 0.8
        plt.plot(F[t][sel][::max(1, ny // 40)], yc[sel][::max(1, ny // 40)], 'o', ms=3.2, mfc='none', color=SHADES[k])
    plt.xlabel('u / U$_0$'); plt.ylabel('y (m)'); plt.title(f'L1-P05: velocity profiles, lines exact, circles {best} ({TAG})', fontsize=10)
    plt.legend(frameon=False, fontsize=9); plt.tight_layout(); fig(rel, 'l1p05-profiles.svg')
    plt.figure(figsize=(6.4, 4.2)); tt = np.linspace(0.01, 2, 400)
    plt.loglog(tt, mu / np.sqrt(math.pi * nu * tt), color=INK, lw=1.4, label='exact $\\mu U_0/\\sqrt{\\pi\\nu t}$')
    for k, r in enumerate(x for x in sorted(store) if x.startswith('ny200_') and 'Euler' not in x):
        Fr = store[r]; ts = sorted(t for t in Fr if t > 0)
        plt.loglog(ts, [-mu * wallgrad(Fr[t], 1.0, 1.0) for t in ts], 'o-', ms=3, lw=0.8, color=SHADES[k], label=r)
    plt.xlabel('t (s)'); plt.ylabel('wall shear stress (Pa)'); plt.legend(frameon=False, fontsize=8); plt.title('L1-P05: wall shear stress at the written times', fontsize=10)
    plt.tight_layout(); fig(rel, 'l1p05-wallshear.svg')

# ---------------- L1-P06 ----------------
def fit_cycle(ts, vs, om=2 * math.pi):
    A = np.column_stack([np.sin(om * ts), np.cos(om * ts), np.ones_like(ts), ts - ts.mean()])
    c = np.linalg.lstsq(A, vs, rcond=None)[0]; R = math.hypot(c[0], c[1]); lag = math.degrees(math.atan2(-c[1], c[0]))
    return R, lag, c[2]

def p06():
    rel, nu, mu, om = 'L1/P06-oscillating-plate', 0.01, 0.01, 2 * math.pi
    ds = math.sqrt(2 * nu / om); rows = []; cyc = {}
    for r in runs('L1-P06'):
        F = fields('L1-P06', r); ts = np.array(sorted(t for t in F if t > 0)); H = 0.5
        u01 = np.array([interp(F[t], H, 0.1) for t in ts]); u005 = np.array([interp(F[t], H, 0.05) for t in ts])
        tau = np.array([mu * wallgrad(F[t], H, math.sin(om * t)) for t in ts])
        last = ts > 9 + 1e-9
        a1, l1, m1 = fit_cycle(ts[last], u01[last]); a2, l2, _ = fit_cycle(ts[last], u005[last]); at, lt, _ = fit_cycle(ts[last], tau[last])
        cyc[r] = [fit_cycle(ts[(ts > c - 1 + 1e-9) & (ts <= c + 1e-9)], u01[(ts > c - 1 + 1e-9) & (ts <= c + 1e-9)])[0] for c in range(1, 11)]
        rows.append(dict(run=r, ny=len(F[ts[0]]), amp01=a1, lag01=l1 % 360, mean01=m1, amp005=a2, lag005=l2 % 360, tau_amp=at, tau_lag=lt))
    rows.append(dict(run='exact', ny=0, amp01=math.exp(-0.1 / ds), lag01=math.degrees(0.1 / ds), mean01=0, amp005=math.exp(-0.05 / ds),
                     lag005=math.degrees(0.05 / ds), tau_amp=mu * math.sqrt(2) / ds, tau_lag=135.0))
    savecsv(rel, rows, ['ny', 'amp01', 'lag01', 'mean01', 'amp005', 'lag005', 'tau_amp', 'tau_lag'])
    best = 'ny400_dt0.00625' if 'ny400_dt0.00625' in cyc else sorted(cyc)[-1]
    F = fields('L1-P06', best); H = 0.5; y = np.linspace(0, 0.3, 300)
    plt.figure(figsize=(6.4, 4.2))
    for k, ph in enumerate((0, 0.25, 0.5, 0.75)):
        t = 9 + ph; plt.plot(np.exp(-y / ds) * np.sin(om * t - y / ds), y, color=SHADES[k], lw=1.6, label=f'exact, ωt = {int(ph*360)}°')
        tk = min(F, key=lambda s: abs(s - t)); ny = len(F[tk]); yc = (np.arange(ny) + 0.5) * H / ny; sel = yc <= 0.3
        plt.plot(F[tk][sel][::max(1, ny // 60)], yc[sel][::max(1, ny // 60)], 'o', ms=3, mfc='none', color=SHADES[k])
    plt.xlabel('u / U$_0$'); plt.ylabel('y (m)'); plt.title(f'L1-P06: profiles in cycle 10, circles {best} ({TAG})', fontsize=10)
    plt.legend(frameon=False, fontsize=9); plt.tight_layout(); fig(rel, 'l1p06-profiles.svg')
    plt.figure(figsize=(6.4, 4.0))
    for k, r in enumerate(x for x in sorted(cyc) if x.startswith('ny400_') and 'Euler' not in x):
        plt.plot(range(1, 11), cyc[r], 'o-', ms=3.5, color=SHADES[k], label=r)
    plt.axhline(math.exp(-0.1 / ds), color=INK, lw=1, ls='--', label='exact periodic amplitude')
    plt.xlabel('cycle'); plt.ylabel('amplitude of u at y = 0.1 m (/U$_0$)'); plt.legend(frameon=False, fontsize=8)
    plt.title('L1-P06: how fast the start-up washes out', fontsize=10); plt.tight_layout(); fig(rel, 'l1p06-cycles.svg')

# ---------------- L3-P06 ----------------
def p06slab():
    rel, L, a, k = 'L3/P06-slab-conduction', 0.05, 1e-5, 16.0
    n = np.arange(200); lam = (2 * n + 1) * math.pi / 2
    th = lambda x, t: np.sum(4 * (-1) ** n / ((2 * n + 1) * math.pi) * np.cos(lam * x / L) * np.exp(-lam ** 2 * a * t / L ** 2))
    Tex = lambda x, t: 400 - 100 * th(x, t)
    rows = []; store = {}
    for r in runs('L3-P06'):
        F = fields('L3-P06', r); store[r] = F; ny = len(F[100.0]); H = 0.1
        ts = np.array(sorted(t for t in F if t > 0)); Tc = np.array([interp(F[t], H, 0.05) for t in ts])
        i = np.where(Tc >= 390)[0][0]; t390 = ts[i - 1] + (390 - Tc[i - 1]) * (ts[i] - ts[i - 1]) / (Tc[i] - Tc[i - 1])
        rows.append(dict(run=r, ny=ny, Tc50=interp(F[50.0], H, 0.05), Tc100=interp(F[100.0], H, 0.05), Tc250=interp(F[250.0], H, 0.05),
                         Tq100=interp(F[100.0], H, 0.025), t390=t390, q100=-k * wallgrad(F[100.0], H, 400.0)))
    q = k * 100 * 2 / L * float(np.sum(np.exp(-lam ** 2 * a * 100 / L ** 2)))
    rows.append(dict(run='exact', ny=0, Tc50=Tex(0, 50), Tc100=Tex(0, 100), Tc250=Tex(0, 250), Tq100=Tex(0.025, 100), t390=257.776, q100=q))
    savecsv(rel, rows, ['ny', 'Tc50', 'Tc100', 'Tc250', 'Tq100', 't390', 'q100'])
    best = 'ny80_dt1.25_backward' if 'ny80_dt1.25_backward' in store else sorted(store)[-1]
    F = store[best]; y = np.linspace(0, 0.1, 300)
    plt.figure(figsize=(6.4, 4.2))
    for kk, t in enumerate((25.0, 100.0, 250.0, 500.0)):
        plt.plot(y * 1000, [Tex(abs(v - 0.05), t) for v in y], color=SHADES[kk], lw=1.6, label=f'exact, t = {t:g} s')
        ny = len(F[t]); yc = (np.arange(ny) + 0.5) * 0.1 / ny
        plt.plot(yc[::max(1, ny // 30)] * 1000, F[t][::max(1, ny // 30)], 'o', ms=3, mfc='none', color=SHADES[kk])
    plt.xlabel('position across the slab (mm)'); plt.ylabel('T (K)'); plt.title(f'L3-P06: temperature profiles, circles {best} ({TAG})', fontsize=10)
    plt.legend(frameon=False, fontsize=9); plt.tight_layout(); fig(rel, 'l3p06-profiles.svg')
    plt.figure(figsize=(6.4, 4.0))
    for sch, mk in (('Euler', 'o-'), ('backward', 's-')):
        pts = sorted((float(re.search(r'dt([0-9.]+)', r['run']).group(1)), abs(r['Tc100'] - Tex(0, 100)))
                     for r in rows if r['run'].startswith('ny80_') and r['run'].endswith(sch))
        if pts: plt.loglog(*zip(*pts), mk, ms=4, label=sch)
    plt.xlabel('time step (s)'); plt.ylabel('|error| in centre T at 100 s (K)'); plt.legend(frameon=False, fontsize=9)
    plt.title('L3-P06: time-step study on the 80-cell mesh', fontsize=10); plt.tight_layout(); fig(rel, 'l3p06-timestep.svg')

if __name__ == '__main__':
    for f in (p05, p06, p06slab):
        try: f()
        except FileNotFoundError as e: print('skip', f.__name__, e)
