---
title: Convergence habits
description: Residuals, monitors and imbalances, and how to tell converged from stalled.
order: 5
topics: [convergence, residuals, monitors]
related: [L1-P01]
---

A run is converged when the answer you will report has stopped changing, not when a residual crosses a default line.

1. **Residuals** show the equations are being satisfied. Tighten them for benchmarks: Fluent's default absolute criterion of 10⁻³ stops far too early. In L1-P01 (OpenFOAM, Re = 1000, 128²), stopping at residual 10⁻³ after 258 iterations gave max deviations of 0.039 and 0.035 against Ghia instead of 0.006 and 0.011: a plausible-looking but unfinished flow.
2. **Monitors** of the quantity you report (a minimum velocity on a line, a force, an outlet temperature) must be flat to the digit you care about.
3. **Imbalances**: net mass (and energy, where solved) through all boundaries should be about zero. Trivially true in a closed cavity, so make it a habit there and it will catch real errors later.
4. **Stalled vs converged**: residuals that flatten above the target while the monitor is still moving mean a stall (single precision, a bad mesh, a too-large pseudo time step). Residuals that flatten while the monitor is flat may simply be at round-off: check before tightening further.

Measured examples live in each problem's "Mistakes and what-ifs" section.
