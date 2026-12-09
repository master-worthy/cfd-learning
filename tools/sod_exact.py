#!/usr/bin/env python3
"""Exact solution of the Riemann problem for the 1D Euler equations, ideal gas (written for L4-P02, Sod shock tube).

Method: the star-region pressure p* solves f_L(p*) + f_R(p*) + (u_R - u_L) = 0, where f_K is the shock (Rankine-Hugoniot)
relation if p* > p_K and the isentropic rarefaction relation otherwise; solved by Newton iteration to machine precision.
The solution is self-similar in x/t; sample() returns rho, u, p at given points.
Usage (repository root): python tools/sod_exact.py   -> writes the reference CSVs of L4-P02
"""
import math, os

G = 1.4


def f_and_df(p, rho, pk):
    a = math.sqrt(G * pk / rho)
    if p > pk:                                  # shock
        A, B = 2 / ((G + 1) * rho), (G - 1) / (G + 1) * pk
        s = math.sqrt(A / (p + B))
        return (p - pk) * s, s * (1 - (p - pk) / (2 * (p + B)))
    r = p / pk                                  # rarefaction
    return 2 * a / (G - 1) * (r ** ((G - 1) / (2 * G)) - 1), (1 / (rho * a)) * r ** (-(G + 1) / (2 * G))


def star(L, R):
    (rl, ul, pl), (rr, ur, pr) = L, R
    p = 0.5 * (pl + pr)
    for _ in range(100):
        fl, dl = f_and_df(p, rl, pl); fr, dr = f_and_df(p, rr, pr)
        dp = (fl + fr + ur - ul) / (dl + dr); p = max(p - dp, 1e-14)
        if abs(dp) < 1e-15 * p: break
    fl, _ = f_and_df(p, rl, pl); fr, _ = f_and_df(p, rr, pr)
    return p, 0.5 * (ul + ur) + 0.5 * (fr - fl)


def waves(L, R):
    """Return p*, u*, rho*L, rho*R and the wave speeds (head and tail of a rarefaction, or shock speed)."""
    (rl, ul, pl), (rr, ur, pr) = L, R
    ps, us = star(L, R)
    al, ar = math.sqrt(G * pl / rl), math.sqrt(G * pr / rr)
    gm = (G - 1) / (G + 1)
    out = dict(p_star=ps, u_star=us)
    if ps <= pl:   # left rarefaction
        rsl = rl * (ps / pl) ** (1 / G); asl = al * (ps / pl) ** ((G - 1) / (2 * G))
        out.update(rho_star_L=rsl, left='rarefaction', head_L=ul - al, tail_L=us - asl)
    else:
        rsl = rl * ((ps / pl + gm) / (gm * ps / pl + 1))
        out.update(rho_star_L=rsl, left='shock', shock_L=ul - al * math.sqrt((G + 1) / (2 * G) * ps / pl + (G - 1) / (2 * G)))
    if ps > pr:    # right shock
        rsr = rr * ((ps / pr + gm) / (gm * ps / pr + 1))
        out.update(rho_star_R=rsr, right='shock', shock_R=ur + ar * math.sqrt((G + 1) / (2 * G) * ps / pr + (G - 1) / (2 * G)))
    else:
        rsr = rr * (ps / pr) ** (1 / G); asr = ar * (ps / pr) ** ((G - 1) / (2 * G))
        out.update(rho_star_R=rsr, right='rarefaction', head_R=ur + ar, tail_R=us + asr)
    return out


def sample(L, R, s):
    """rho, u, p at x/t = s (this solver covers a left rarefaction and a right shock, the Sod configuration)."""
    (rl, ul, pl), (rr, ur, pr) = L, R
    w = waves(L, R); assert w['left'] == 'rarefaction' and w['right'] == 'shock'
    al = math.sqrt(G * pl / rl)
    if s < w['head_L']: return rl, ul, pl
    if s < w['tail_L']:
        u = 2 / (G + 1) * (al + (G - 1) / 2 * ul + s); c = 2 / (G + 1) * (al + (G - 1) / 2 * (ul - s))
        rho = rl * (c / al) ** (2 / (G - 1)); return rho, u, pl * (c / al) ** (2 * G / (G - 1))
    if s < w['u_star']: return w['rho_star_L'], w['u_star'], w['p_star']
    if s < w['shock_R']: return w['rho_star_R'], w['u_star'], w['p_star']
    return rr, ur, pr


SOD_L, SOD_R, X0, T_END = (1.0, 0.0, 1.0), (0.125, 0.0, 0.1), 0.5, 0.2

if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data = os.path.join(root, 'src/content/problems/L4/P02-sod-shock-tube/data')
    os.makedirs(data, exist_ok=True)
    w = waves(SOD_L, SOD_R)
    rows = [('p_star', w['p_star'], 'pressure between the rarefaction and the shock'),
            ('u_star', w['u_star'], 'velocity of the contact (and of the whole star region)'),
            ('rho_star_L', w['rho_star_L'], 'density left of the contact'),
            ('rho_star_R', w['rho_star_R'], 'density right of the contact (behind the shock)'),
            ('shock_speed', w['shock_R'], ''), ('rarefaction_head_speed', w['head_L'], ''), ('rarefaction_tail_speed', w['tail_L'], ''),
            ('x_shock_t0.2', X0 + w['shock_R'] * T_END, 'shock position at t = 0.2'),
            ('x_contact_t0.2', X0 + w['u_star'] * T_END, 'contact position at t = 0.2'),
            ('x_head_t0.2', X0 + w['head_L'] * T_END, 'rarefaction head at t = 0.2'),
            ('x_tail_t0.2', X0 + w['tail_L'] * T_END, 'rarefaction tail at t = 0.2')]
    with open(os.path.join(data, 'exact_values.csv'), 'w') as fh:
        fh.write('# Exact Riemann solution for Sod: left (rho, u, p) = (1, 0, 1), right (0.125, 0, 0.1), gamma = 1.4, diaphragm x = 0.5; tools/sod_exact.py\n')
        fh.write('quantity,value,meaning\n')
        for k, v, m in rows: fh.write(f'{k},{v:.6f},{m}\n'); print(f'{k:24s} {v:.8f}')
    with open(os.path.join(data, 'exact_profiles_t0.2.csv'), 'w') as fh:
        fh.write('# Exact Sod solution at t = 0.2 on 1001 points; tools/sod_exact.py\nx,rho,u,p,e\n')
        for i in range(1001):
            x = i / 1000; r, u, p = sample(SOD_L, SOD_R, (x - X0) / T_END)
            fh.write(f'{x:.4f},{r:.6f},{u:.6f},{p:.6f},{p / ((G - 1) * r):.6f}\n')
