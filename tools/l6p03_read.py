#!/usr/bin/env python3
"""Read an L6-P03 run (ascii fields U, s1, s2 and cell centres C) and return centreline and half-width data.
Usage: python tools/l6p03_read.py <run dir> [time]
"""
import os, re, sys
import numpy as np


def _list(path, vec=False):
    s = open(path).read()
    m = re.search(r'internalField\s+nonuniform\s+List<(scalar|vector)>\s*(\d+)\s*\(', s)
    n = int(m.group(2)); body = s[m.end():]
    if vec:
        v = re.findall(r'\(([^()]+)\)', body[:body.index('\n)')])[:n]
        return np.array([[float(t) for t in x.split()] for x in v])
    return np.array(body.split(None, n)[:n], float)


def analyse(d, time=None):
    if time is None:
        time = max((t for t in os.listdir(d) if re.fullmatch(r'[0-9.]+', t) and t != '0'), key=float)
    C = _list(os.path.join(d, time, 'C'), True); U = _list(os.path.join(d, time, 'U'), True)
    S = {k: _list(os.path.join(d, time, k)) for k in ('s1', 's2')}
    x, r = C[:, 0], np.hypot(C[:, 1], C[:, 2])
    xs = np.unique(np.round(x, 9))
    out = dict(x=xs, umax=[], c1=[], c2=[], rhu=[], rh1=[], rh2=[], K=[], Q1=[], Q2=[])
    for xv in xs:
        k = np.where(np.abs(x - xv) < 1e-8)[0]; k = k[np.argsort(r[k])]
        rr, uu = r[k], U[k, 0]
        out['umax'].append(uu[0])
        def half(f):
            i = np.where(f < 0.5 * f[0])[0][0]
            return rr[i - 1] + (f[i - 1] - 0.5 * f[0]) / (f[i - 1] - f[i]) * (rr[i] - rr[i - 1])
        out['rhu'].append(half(uu))
        # fluxes: midpoint rule on cell rings (cell centre radius, ring width from neighbouring centres)
        edges = np.concatenate([[0], 0.5 * (rr[1:] + rr[:-1]), [rr[-1] + 0.5 * (rr[-1] - rr[-2])]])
        dA = np.pi * (edges[1:]**2 - edges[:-1]**2)
        out['K'].append(np.sum(uu**2 * dA))
        for j, s in (('1', S['s1']), ('2', S['s2'])):
            cc = s[k]; out['c' + j].append(cc[0]); out['rh' + j].append(half(cc)); out['Q' + j].append(np.sum(uu * cc * dA))
    for kk in list(out):
        out[kk] = np.array(out[kk])
    return out


def fit(x, y, lo, hi):
    m = (x >= lo) & (x <= hi)
    return np.polyfit(x[m], y[m], 1)


if __name__ == '__main__':
    o = analyse(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    for xv in (5, 10, 20, 30, 40, 50):
        i = np.argmin(abs(o['x'] - xv))
        print(f"x={o['x'][i]:.2f} umax={o['umax'][i]:.5f} c1={o['c1'][i]:.5f} c2={o['c2'][i]:.5f} rhu={o['rhu'][i]:.4f} rh2={o['rh2'][i]:.4f} K={o['K'][i]:.5f} Q1={o['Q1'][i]:.5f} Q2={o['Q2'][i]:.5f}")
    for lo, hi in ((20, 50), (30, 55)):
        print(lo, hi, 'slope 1/u', fit(o['x'], 1 / o['umax'], lo, hi)[0], '1/c1', fit(o['x'], 1 / o['c1'], lo, hi)[0], '1/c2', fit(o['x'], 1 / o['c2'], lo, hi)[0],
              'spread u', fit(o['x'], o['rhu'], lo, hi)[0], 'spread c2', fit(o['x'], o['rh2'], lo, hi)[0])
