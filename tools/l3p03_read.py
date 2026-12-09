#!/usr/bin/env python3
"""Read the L3-P03 region T fields (ascii) and return the derived quantities.
Cell order: blockMesh numbers cells with x fastest, then y; splitMeshRegions keeps that order inside each region.
Usage: python tools/l3p03_read.py <case or run dir> <N> [time]
"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3p03_exact as ex


def read_internal(path):
    s = open(path).read()
    m = re.search(r'internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(', s)
    n = int(m.group(1))
    return np.array(s[m.end():].split(None, n)[:n], dtype=float)


def analyse(d, N, time=None):
    nx, nf, ns = 100 * N, 10 * N, 4 * N
    if time is None:
        time = max((t for t in os.listdir(d) if re.fullmatch(r'[0-9.]+', t) and t != '0'), key=float)
    TA = read_internal(os.path.join(d, time, 'fluidA', 'T')).reshape(nf, nx)
    TB = read_internal(os.path.join(d, time, 'fluidB', 'T')).reshape(nf, nx)
    TS = read_internal(os.path.join(d, time, 'solid', 'T')).reshape(ns, nx)
    dx = ex.L / nx
    x = (np.arange(nx) + 0.5) * dx
    TbA, TbB = TA.mean(axis=0), TB.mean(axis=0)            # uniform velocity: bulk = area mean
    dys = ex.t / ns
    ys = ex.H + (np.arange(ns) + 0.5) * dys
    # solid profile is linear in y (exact): least-squares slope and intercept per column
    A = np.vstack([ys, np.ones_like(ys)]).T
    coef, *_ = np.linalg.lstsq(A, TS, rcond=None)
    slope, icpt = coef
    q = -ex.kw * slope                                       # W/m2, from A (y < H) to B
    TiA = slope * ex.H + icpt
    Tin_A, Tin_B = 350.0, 300.0
    Uloc = q / (TbA - TbB)
    theta = (TiA - TbB) / (TbA - TbB)
    i = np.argmin(abs(x - 0.5))
    # middle value: average of the two columns either side of x = 0.5
    sel = [nx // 2 - 1, nx // 2]
    out = dict(N=N, cells=nx * (2 * nf + ns), U_mid=Uloc[sel].mean(), theta_mid=theta[sel].mean(),
               q_mid=q[sel].mean(), dTb_mid=(TbA - TbB)[sel].mean(),
               ToutA=TA[:, -1].mean(), ToutB=TB[:, 0].mean())
    out['eps'] = (Tin_A - out['ToutA']) / (Tin_A - Tin_B)
    out['eps_B'] = (out['ToutB'] - Tin_B) / (Tin_A - Tin_B)
    out['profiles'] = dict(x=x, TbA=TbA, TbB=TbB, TiA=TiA, q=q, U=Uloc, theta=theta, TA=TA, TB=TB, TS=TS)
    return out


if __name__ == '__main__':
    r = analyse(sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
    for k, v in r.items():
        if k != 'profiles':
            print(f'{k:10s} {v}')
    print('exact U', ex.U, 'theta', ex.theta, 'eps ideal', ex.eps)
