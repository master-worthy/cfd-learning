#!/usr/bin/env python3
"""Download zips for L1-P05, L1-P06, L3-P06 (same layout and fixed timestamps as tools/make_downloads.py).
Usage (repository root): python3 tools/make_downloads_batch3.py"""
import os, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = (2026, 1, 1, 0, 0, 0)
P = {'L1-P05': 'src/content/problems/L1/P05-impulsive-plate', 'L1-P06': 'src/content/problems/L1/P06-oscillating-plate',
     'L3-P06': 'src/content/problems/L3/P06-slab-conduction'}
def add(z, src, arc):
    src = os.path.join(ROOT, src)
    files = [src] if os.path.isfile(src) else sorted(os.path.join(d, f) for d, _, fs in os.walk(src) for f in fs)
    for f in files:
        a = arc if os.path.isfile(src) else os.path.join(arc, os.path.relpath(f, src))
        zi = zipfile.ZipInfo(a, FIXED); zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = (0o755 if os.access(f, os.X_OK) else 0o644) << 16
        z.writestr(zi, open(f, 'rb').read())
for pid, folder in P.items():
    k = pid.replace('-', ''); out = os.path.join(ROOT, 'public/files', pid); os.makedirs(out, exist_ok=True)
    plan = {f'{k}_fluent_meshes.zip': [(f'cases/{pid}/fluent-meshes', f'{k}_fluent_meshes')],
            f'{k}_openfoam_ESI.zip': [(f'cases/{pid}/openfoam-esi', f'{k}_openfoam_ESI')],
            f'{k}_openfoam_Foundation.zip': [(f'cases/{pid}/openfoam-foundation', f'{k}_openfoam_Foundation')],
            f'{k}_reference_data.zip': [(f'{folder}/data', f'{k}_reference_data'), ('tools/batch3_exact.py', f'{k}_reference_data/batch3_exact.py'),
                                        ('tools/plot_batch3.py', f'{k}_reference_data/plot_batch3.py')]}
    for name, items in plan.items():
        with zipfile.ZipFile(os.path.join(out, name), 'w') as z:
            for s, a in items: add(z, s, a)
        print('wrote', f'public/files/{pid}/{name}')
