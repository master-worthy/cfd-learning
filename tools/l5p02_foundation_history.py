#!/usr/bin/env python3
"""L5-P02 Foundation: build the ESI-layout history postProcessing/bubble/0/volFieldValue.dat (t, int alpha, int alpha y,
int alpha v; all x depth) from the Foundation volFieldValue outputs. int(alpha y) is integrated in time from int(alpha v)
(trapezoid rule) between the alpha fields written every 0.02, where int(alpha y) is taken from the field itself; the
largest drift over one interval is printed.
Usage: python3 tools/l5p02_foundation_history.py <run dir> <nx> <ny>
"""
import os, re, sys
import numpy as np
d, nx, ny = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
pp = os.path.join(d, 'postProcessing')
def rows(path, vec):
    out = []
    for l in open(path):
        if l.startswith('#') or not l.strip(): continue
        v = re.findall(r'[-+0-9.eE]+', l); out.append([float(x) for x in v])
    return np.array(out)
a = rows(os.path.join(pp, 'bubble/0/volFieldValue.dat'), False)
m = rows(os.path.join(pp, 'bubbleMoments/0/volFieldValue.dat'), True)
ta = {round(t, 12): A for t, A in a[:, :2]}
t = m[:, 0]; A = np.array([ta[round(x, 12)] for x in t]); av = m[:, 2]
dy = 2.0 / ny
yc = np.repeat((np.arange(ny) + 0.5) * dy, nx)
anchors = {0: 0.5 * A[0]}                                  # index -> int(alpha y) from the written alpha field
for td in sorted((x for x in os.listdir(d) if re.fullmatch(r'[0-9.]+', x) and x != '0'), key=float):
    b = open(os.path.join(d, td, 'alpha.bubble'), 'rb').read()
    mm = re.search(rb'internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(', b)
    al = np.frombuffer(b[mm.end():mm.end() + 8 * nx * ny], dtype='<f8')
    i = int(np.argmin(abs(t - float(td))))
    anchors[i] = (al * yc).sum() / al.sum() * A[i]
inc = np.concatenate(([0.0], np.cumsum(0.5 * (av[1:] + av[:-1]) * np.diff(t))))   # time integral of int(alpha v)
ay = np.empty_like(t); drift = 0.0; keys = sorted(anchors)
for k, i0 in enumerate(keys):
    i1 = keys[k + 1] if k + 1 < len(keys) else len(t) - 1
    ay[i0:i1 + 1] = anchors[i0] + inc[i0:i1 + 1] - inc[i0]
    if k + 1 < len(keys): drift = max(drift, abs(anchors[i0] + inc[i1] - inc[i0] - anchors[i1]) / A[i1])
os.rename(os.path.join(pp, 'bubble/0/volFieldValue.dat'), os.path.join(pp, 'bubble/0/volFieldValue_foundation_area.dat'))
with open(os.path.join(pp, 'bubble/0/volFieldValue.dat'), 'w') as f:
    f.write('# Time volIntegrate(alpha.bubble) int(alpha y) [time integral of int(alpha v)] volIntegrate(alpha.bubble,U)_y\n')
    for i in range(len(t)): f.write(f'{t[i]:.8g} {A[i]:.10e} {ay[i]:.10e} {av[i]:.10e}\n')
print(f'y_c: largest drift of the time integral over one 0.02 write interval {drift:.2e} (reset at each written field)')
