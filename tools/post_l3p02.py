#!/usr/bin/env python3
"""Post-process the L3-P02 runs: mean Nusselt number on the hot and cold walls, umax on x = 0.5 and vmax on y = 0.5.
Nu uses the same wall gradient the solver uses for the wall heat flux: (T_wall - T_P)/(dx/2) for the wall-adjacent cells.
Writes data/l3p02_results.csv. Usage (repository root): python tools/post_l3p02.py
"""
import os, re, glob, csv
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def internal(path):
    txt = open(path).read()
    m = re.search(r'internalField\s+nonuniform\s+List<(\w+)>\s*(\d+)\s*\(', txt)
    n = int(m.group(2)); body = txt[m.end():]
    if m.group(1) == 'scalar':
        return np.array(body.split(None, n)[:n], float)
    vals = re.findall(r'\(([^()]*)\)', body)[:n]
    return np.array([v.split() for v in vals], float)


def latest(d):
    ts = [t for t in os.listdir(d) if re.fullmatch(r'[0-9.e+-]+', t) and t != '0']
    return os.path.join(d, max(ts, key=float))


def raw(path):
    return np.loadtxt(path)


def analyse(d):
    t = latest(d)
    T = internal(f'{t}/T'); C = internal(f'{t}/C'); U = internal(f'{t}/U')
    n = int(round(np.sqrt(len(T)))); dx = 1.0 / n
    hot = C[:, 0] < dx; cold = C[:, 0] > 1 - dx
    nu_hot = np.mean((1 - T[hot]) / (dx / 2)); nu_cold = np.mean((T[cold] - 0) / (dx / 2))
    tdir = os.path.basename(t)
    v = raw(glob.glob(f'{d}/postProcessing/sampleLines/{tdir}/vertical_*U*.xy')[0])
    hz = raw(glob.glob(f'{d}/postProcessing/sampleLines/{tdir}/horizontal_*U*.xy')[0])
    # columns: coordinate, T, Ux, Uy, Uz
    iu = np.argmax(v[:, 2]); iv = np.argmax(hz[:, 3])
    it = int(open(f'{d}/log.solver').read().split('converged in')[-1].split()[0]) if 'converged in' in open(f'{d}/log.solver').read() else -1
    return dict(n=n, nu_hot=nu_hot, nu_cold=nu_cold, umax=v[iu, 2], y_umax=v[iu, 0], vmax=hz[iv, 3], x_vmax=hz[iv, 0], iterations=it)


def main():
    rows = []
    for d in sorted(glob.glob(f'{ROOT}/runs/L3-P02/Ra*_*')):
        ra, _ = os.path.basename(d).split('_')
        try:
            r = analyse(d)
        except Exception as e:
            print('skip', d, e); continue
        r = dict(case=ra, **r); rows.append(r)
        print(', '.join(f'{k}={v:.6g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()))
    rows.sort(key=lambda r: (float(r['case'][2:]), r['n']))
    os.makedirs(f'{ROOT}/data', exist_ok=True)
    with open(f'{ROOT}/data/l3p02_results.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == '__main__':
    main()
