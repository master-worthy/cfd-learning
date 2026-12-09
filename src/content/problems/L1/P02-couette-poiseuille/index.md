---
type: problem
id: L1-P02
title: Plane Couette and Poiseuille channel
level: 1
domain: [fluid]
physics: [laminar, steady, incompressible]
competencies: [C1, C3, C4, C6, C9, C10]
topics: [exact solution, periodic boundary, mean-flow forcing, moving wall, entrance length, order of accuracy]
time: 2-3 h
difficulty: 1
tracks: [C, S]
source: {name: "Exact solutions of the Navier–Stokes equations for fully developed plane flow (derived step by step on the Solution tab)"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Every graded value is an exact closed-form result, derived on the Solution tab. No external table is needed."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen; periodic setup labels not yet matched to the 2025 R2 help."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "Cases run with OpenFOAM ESI v2412 (cloud, 2026-12-09) on three meshes and match the exact solutions. Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Run with Foundation OpenFOAM v14 on the owner's laptop (2026-12-09), three meshes per case: profiles equal to ESI to 1e-8 and the same dp/dx; `select all;` in fvConstraints works."
fluent_student_ok: true
added: 2026-12-09
draft: false
downloads:
  - {file: P02_fluent_meshes.zip, label: "2D Fluent meshes: periodic segment 1 m × 1 m (4×20, 8×40) and developing channel 20 m × 1 m (200×20, 400×40)", tracks: [C, S], type: Fluent .msh}
  - {file: P02_openfoam_ESI.zip, label: "Poiseuille, Couette and developing-channel cases, openfoam.com syntax, with Allrun", tracks: [C, S], type: OpenFOAM case}
  - {file: P02_openfoam_Foundation.zip, label: "The same cases in openfoam.org syntax (foamRun)", tracks: [C, S], type: OpenFOAM case, note: "run on v14"}
  - {file: P02_reference_data.zip, label: "Exact profiles as CSV and Fluent XY files, run results, GCI script", tracks: [all], type: CSV / XY / Python}
check:
  - {key: pois_dpdx, label: "Poiseuille: dp/dx (with its sign)", unit: "Pa/m"}
  - {key: pois_tau_w, label: "Poiseuille: wall shear stress τw", unit: "Pa"}
  - {key: pois_umax, label: "Poiseuille: centreline speed umax", unit: "m/s"}
  - {key: couette_tau, label: "Couette: shear stress τ", unit: "Pa"}
related: [L1-P01, methods/gci, methods/convergence]
---

<div class="q-grid">
<div>

**Problem.** Two infinite parallel plates a distance *H* apart hold an incompressible Newtonian fluid. Far from any entrance the flow no longer changes along the channel: it is *fully developed*. Compute two classic cases and one bonus case:

- **(a) Poiseuille flow.** Both plates are fixed. A constant pressure gradient pushes the fluid so that the mean velocity is Ū.
- **(b) Couette flow.** The bottom plate is fixed and the top plate slides at speed *U* in its own plane. There is no pressure gradient.
- **(c) Developing channel (bonus).** The fluid enters a channel of length 20 H with a uniform velocity Ū. Find how far it travels before the profile of case (a) is reached.

Both (a) and (b) have exact solutions. So this problem is about checking your setup against the truth and watching the error fall as the mesh gets finer.

## Given data

| Item | Value | Unit |
|---|---|---|
| Plate spacing H | 1 (plates at y = 0 and y = H) | m |
| Density ρ | 1 | kg/m³ |
| Dynamic viscosity μ | 0.01 | kg/(m·s) |
| (a) Mean velocity Ū | 1, in +x | m/s |
| (b) Top-plate speed U | 1, in +x | m/s |
| (c) Inlet velocity | uniform 1 m/s; outlet at gauge pressure 0 | m/s |
| Reynolds number Re = ρŪH/μ | 100 | – |
| Walls | No slip | – |

For (a) and (b), a short periodic segment of length L = 1 m stands in for the infinite channel. If your software has no periodic option, use the developing channel of (c) and read the results at x = 15 m.

## Deliverables

1. The velocity profile u(y) for (a) and (b), plotted against your own exact solution.
2. For (a): the pressure gradient dp/dx, the wall shear stress $\tau_w$ and the centreline speed $u_{max}$.
3. For (b): the shear stress τ (it is the same everywhere in the fluid).
4. A 3-mesh study for (a) with 20, 40 and 80 cells across the channel: error against the exact values, observed order p, GCI.
5. For (c): the distance at which the centreline speed reaches 99 % of its fully developed value.

</div>
<div class="q-aside">

![Two panels. Left: a channel between fixed walls with periodic ends and a parabolic velocity profile, mean 1 m/s. Right: the same channel with the top wall sliding at 1 m/s and a straight-line velocity profile.](./fig/p02-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. P02-1. The two periodic cases. The profile shapes are what you should find (drawn by tools/plot_p02.py from the given data).</p>

<div class="passbox">

### Pass criteria

- **dp/dx, $\tau_w$ and $u_{max}$ (a):** within 0.5 % of the exact value with 40 or more cells across. Why: a second-order scheme with 40 cells should be about 4 times closer than that.
- **Shear stress τ (b):** within 0.1 %. Why: the exact profile is a straight line, which a second-order scheme represents exactly.
- **Profiles:** max |u − u_exact| ≤ 0.01 m/s on your finest mesh.
- **Mesh study:** observed order p between 1.8 and 2.2.

</div>
</div>
</div>
