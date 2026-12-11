#!/usr/bin/env python3
"""Mark a problem's OpenFOAM Foundation material as done: replace the Foundation tab in solution.mdx with the text in
<tab.md>, set the foundation badge to pass with <note>, add the Foundation download (index.md and tools/make_downloads.py).
Usage (repository root): python3 tools/set_foundation.py <problem folder> <tab.md> "<note>" "<download label>"
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P, tab, note, label = sys.argv[1:5]
pid = re.search(r'^id: (L\d+-P\d\d)', open(os.path.join(P, 'index.md')).read(), re.M).group(1)
z = pid.replace('-', '')
s = open(os.path.join(P, 'solution.mdx')).read()
a = s.index('<Tab name="OpenFOAM Foundation">'); b = s.index('</Tab>', a) + len('</Tab>')
s = s[:a] + '<Tab name="OpenFOAM Foundation">\n\n' + open(tab).read().strip() + '\n\n</Tab>' + s[b:]
open(os.path.join(P, 'solution.mdx'), 'w').write(s)
t = open(os.path.join(P, 'index.md')).read()
t = re.sub(r'foundation: (pending|amber)([,}])', r'foundation: pass\2', t, count=1)
t = re.sub(r'^  foundation: ".*"$', '  foundation: "' + note.replace('"', "'") + '"', t, count=1, flags=re.M)
if f'{z}_openfoam_Foundation.zip' not in t:
    m = re.search(rf'^  - \{{file: {z}_openfoam_ESI\.zip.*$', t, re.M)
    t = t[:m.end()] + f'\n  - {{file: {z}_openfoam_Foundation.zip, label: "{label}", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}}' + t[m.end():]
open(os.path.join(P, 'index.md'), 'w').write(t)
d = open(os.path.join(ROOT, 'tools/make_downloads.py')).read()
if f"'{z}_openfoam_Foundation.zip'" not in d:
    m = re.search(rf"^( +)'{z}_openfoam_ESI\.zip'.*$", d, re.M)
    d = d[:m.end()] + f"\n{m.group(1)}'{z}_openfoam_Foundation.zip': [('cases/{pid}/openfoam-foundation', '{z}_openfoam_Foundation')]," + d[m.end():]
    open(os.path.join(ROOT, 'tools/make_downloads.py'), 'w').write(d)
print(pid, 'foundation set')
