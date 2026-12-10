---
type: problem
id: L4-P02
title: Sod shock tube
level: 4
domain: [fluid]
physics: [compressible, inviscid, transient, shocks]
competencies: [C7, C8]
topics: [Riemann problem, shock wave, contact discontinuity, rarefaction fan, Euler equations, Courant number, explicit time stepping, flux limiter, density-based solver]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact Riemann solution of the Euler equations, computed by tools/sod_exact.py (Newton iteration for the star pressure, method derived on the Solution tab); test case of G. A. Sod (1978), J. Comput. Phys. 27:1–31", doi: "10.1016/0021-9991(78)90023-2"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution computed on the site (script included); the initial data are the standard Sod values."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "rhoCentralFoam on 100–800 cells plus a first-order and a maxCo 0.2 variant, OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "shockFluid case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09), all six runs: same as ESI to 4-5 digits."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L4P02_fluent_meshes.zip, label: "Shock-tube meshes 1 × 0.01 m, 400×1 and 800×1 cells; zones inlet, outlet (ends: set as walls), top, bottom (symmetry)", tracks: [C, S], type: Fluent .msh}
  - {file: L4P02_openfoam_ESI.zip, label: "Sod case, openfoam.com syntax (rhoCentralFoam, setFields)", tracks: [C, S], type: OpenFOAM case}
  - {file: L4P02_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun -solver shockFluid, Kurganov + vanLeer)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L4P02_reference_data.zip, label: "Exact solution (values and profiles at t = 0.2), run results, the exact Riemann solver script", tracks: [all], type: CSV / Python}
check:
  - {key: p_star, label: "Pressure in the region between the rarefaction and the shock, p*"}
  - {key: u_star, label: "Velocity in the same region, u*"}
  - {key: x_shock, label: "Shock position at t = 0.2"}
related: [L1-P01, methods/convergence]
---

<div class="q-grid">
<div>

**Problem.** A tube is divided by a diaphragm into a high-pressure, dense gas on the left and a low-pressure, light gas on the right. At t = 0 the diaphragm bursts. A shock runs into the low-pressure gas, an expansion fan runs back into the high-pressure gas, and between them a contact surface separates the two gases. This is the standard first test of any compressible solver: the exact answer is known, and it contains all three kinds of wave.

Compute the flow until t = 0.2 and compare it with the exact solution.

## Given data

| Item | Left (x < 0.5) | Right (x > 0.5) | Unit |
|---|---|---|---|
| Density ρ | 1 | 0.125 | kg/m³ |
| Velocity u | 0 | 0 | m/s |
| Pressure p | 1 | 0.1 | Pa |

| Item | Value | Unit |
|---|---|---|
| Tube | 0 ≤ x ≤ 1, diaphragm at x = 0.5 | m |
| Gas | ideal, γ = cp/cv = 1.4, inviscid | – |
| End time | 0.2 | s |

The numbers are non-dimensional values written in SI units. Choose a gas constant R (for example R = 1 J/(kg K), so T = p/ρ) and cp = γR/(γ − 1). The waves do not reach the tube ends before t = 0.2, so the end conditions do not matter.

## Deliverables

1. Density, velocity, pressure and internal energy against x at t = 0.2, on top of the exact solution.
2. The pressure p* and velocity u* of the region between the expansion fan and the shock, and the positions of the shock and the contact at t = 0.2.
3. A mesh study (at least three meshes), with the L1 error of the density.
4. A comparison of your second-order scheme with a first-order one on the same mesh.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Profiles at t = 0.2 against the exact solution** (F45, F03). Plot density, velocity, pressure and internal energy along the tube at t = 0.2 with the exact solution.
2. **PP2 · Plots at several times** (F45). Plot density at t = 0.05, 0.1, 0.15 and 0.2 on one figure.
3. **PP3 · Numerical schlieren** (F44, F22). Show the density gradient magnitude along the tube to locate the shock and contact.
4. **PP4 · L1 error from exported data** (F11). Export density at t = 0.2 and compute the L1 error against the exact solution for each mesh.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Point history** (F40, O26). Plot pressure against time at x = 0.7.

</div>
<div class="q-aside">

![Schematic of the Sod shock tube problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l4p02-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L4-P02-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **p* and u*:** within 1 % of the exact values. Why: any conservative scheme gets the plateaus right once the waves have separated; an error above 1 % means the wrong γ, the wrong initial state or a non-conservative formulation.
- **Shock position:** within 0.005 m (two cells of a 400-cell mesh). Why: a wrong shock speed is the classic symptom of a non-conservative scheme.
- **Profiles:** no oscillations larger than about 1 % of the jump behind the shock.

</div>

<p class="muted" style="font-size:13px">Read p* and u* in the middle of the plateau, between the tail of the fan (x ≈ 0.49) and the contact (x ≈ 0.69), not near the discontinuities.</p>

</div>
</div>
