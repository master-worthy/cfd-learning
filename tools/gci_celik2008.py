#!/usr/bin/env python3
"""Grid convergence index after Celik et al. (2008), ASME J. Fluids Eng. 130:078001.

Usage:
  python tools/gci_celik2008.py <key_quantities.csv>           # recompute p, extrapolated value and GCI, compare with the file
  python tools/gci_celik2008.py --values f64 f128 f256          # one quantity, coarse to fine, r = 2

The CSV needs columns Re, quantity, OpenFOAM_64, OpenFOAM_128, OpenFOAM_256 (lines starting with # are skipped).
"""
import csv, math, sys


def gci(f1, f2, f3, r=2.0, Fs=1.25):
    """f1 finest, f3 coarsest, constant refinement ratio r."""
    e21, e32 = f2 - f1, f3 - f2
    osc = (e32 / e21) < 0
    p = abs(math.log(abs(e32 / e21))) / math.log(r)
    fext = (r**p * f1 - f2) / (r**p - 1)
    ea = abs((f1 - f2) / f1)
    return dict(p=p, fext=fext, ea=ea, eext=abs((fext - f1) / fext), gci=Fs * ea / (r**p - 1), osc=osc)


def from_csv(path):
    with open(path, newline='') as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith('#')))
    worst = 0.0
    for r in rows:
        f3, f2, f1 = (float(r[k]) for k in ('OpenFOAM_64', 'OpenFOAM_128', 'OpenFOAM_256'))
        g = gci(f1, f2, f3)
        print(f"Re={r['Re']:>5} {r['quantity']:8s} p={g['p']:.2f} ext={g['fext']: .6f} GCI_fine={100*g['gci']:.3f}%"
              f"{'  OSCILLATORY' if g['osc'] else ''}")
        if 'Richardson_extrapolated' in r and r['Richardson_extrapolated']:
            worst = max(worst, abs(g['fext'] - float(r['Richardson_extrapolated'])))
    print(f"max |difference| from the file's extrapolated column: {worst:.2e}")
    return worst


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == '--values':
        f3, f2, f1 = map(float, sys.argv[2:])
        print(gci(f1, f2, f3))
    elif len(sys.argv) == 2:
        sys.exit(0 if from_csv(sys.argv[1]) < 2e-6 else 1)
    else:
        print(__doc__); sys.exit(2)
