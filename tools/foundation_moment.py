#!/usr/bin/env python3
"""Rewrite a Foundation forces.dat (forces/moments as nested vectors) in the ESI moment.dat layout:
time, total xyz, pressure xyz, viscous xyz. Usage: python3 tools/foundation_moment.py <forces.dat> <moment.dat>
"""
import re, sys
out = open(sys.argv[2], 'w'); out.write('# Time total_x total_y total_z pressure_x pressure_y pressure_z viscous_x viscous_y viscous_z (from Foundation forces.dat)\n')
for l in open(sys.argv[1]):
    if l.startswith('#') or not l.strip(): continue
    v = [float(x) for x in re.findall(r'[-+0-9.eE]+', l.split(None, 1)[1])]
    pm, vm = v[6:9], v[9:12]
    out.write(l.split()[0] + ' ' + ' '.join(f'{x:.12e}' for x in [a + b for a, b in zip(pm, vm)] + pm + vm) + '\n')
