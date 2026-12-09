#!/usr/bin/env python3
"""Write the exact Bickley-jet profiles (u, v, scalars with Sc = 1 and 2) on the inlet faces of 0/U, 0/s1, 0/s2.
Needs 0/C (postProcess -func writeCellCentres -time 0). K = Q = 1, nu = 0.01, inlet at x = 10 from the virtual origin."""
import math, re
K, Q, nu = 1.0, 1.0, 0.01
B = (K / (48 * nu**2))**(1 / 3)
A = (3 * K**2 / (32 * nu))**(1 / 3) / B
I = lambda m: math.sqrt(math.pi) * math.gamma(m / 2) / math.gamma((m + 1) / 2)

s = open('0/C').read()
blk = s[s.index('inlet', s.index('boundaryField')):]
m = re.search(r'value\s+nonuniform\s+List<vector>\s*(\d+)\s*\(', blk)
n = int(m.group(1))
pts = [tuple(float(t) for t in q.split()) for q in re.findall(r'\(([^()]+)\)', blk[m.end():])[:n]]
U, S1, S2 = [], [], []
for x, y, z in pts:
    e = B * y / x**(2 / 3)
    U.append((A * B * x**(-1 / 3) / math.cosh(e)**2, A / 3 * x**(-2 / 3) * (2 * e / math.cosh(e)**2 - math.tanh(e)), 0.0))
    S1.append(Q / (A * I(4)) * x**(-1 / 3) / math.cosh(e)**2)
    S2.append(Q / (A * I(6)) * x**(-1 / 3) / math.cosh(e)**4)


def put(path, values, vec):
    t = open(path).read()
    lst = '\n'.join('(%.12g %.12g %.12g)' % v if vec else '%.12g' % v for v in values)
    new = 'value nonuniform List<%s> %d\n(\n%s\n);' % ('vector' if vec else 'scalar', len(values), lst)
    old = 'value uniform (0 0 0);' if vec else 'value uniform 0;'
    i = t.index('inlet', t.index('boundaryField'))
    j = t.index(old, i)
    open(path, 'w').write(t[:j] + new + t[j + len(old):])


put('0/U', U, True); put('0/s1', S1, False); put('0/s2', S2, False)
print('inlet profiles written on', n, 'faces')
