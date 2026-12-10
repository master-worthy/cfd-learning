---
type: problem
id: L4-P04
title: Rotating cylinder or Taylor–Couette
level: 4
domain: [fluid]
physics: [laminar, steady, incompressible, rotating walls]
competencies: [C7, C8]
topics: [circular Couette flow, rotating wall boundary condition, torque, curved meshes, O-grid, Taylor number, exact solution]
time: 2 h
difficulty: 1
tracks: [C, S]
source: {name: "Exact solution of the Navier–Stokes equations for flow between concentric rotating cylinders (circular Couette flow), derived on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "simpleFoam on three O-grid meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Steady incompressibleFluid case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: identical to ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L4P04_fluent_meshes.zip, label: "Annulus O-grid meshes R1 = 0.5 m, R2 = 1 m: 96×20 and 192×40 cells; zones inner, outer (walls)", tracks: [C, S], type: Fluent .msh}
  - {file: L4P04_openfoam_ESI.zip, label: "Couette case, openfoam.com syntax (simpleFoam, rotatingWallVelocity, forces function object)", tracks: [C, S], type: OpenFOAM case}
  - {file: L4P04_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleFluid, steady, rotatingWallVelocity)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L4P04_reference_data.zip, label: "Run results, GCI table and script", tracks: [all], type: CSV / Python}
check:
  - {key: torque, label: "Torque on the inner cylinder per metre of length (N·m/m)"}
  - {key: u_r075, label: "Tangential velocity at r = 0.75 m (m/s)"}
related: [L1-P02, L4-P05]
---

<div class="q-grid">
<div>

**Problem.** Fluid fills the gap between two long concentric cylinders. The inner cylinder turns at a constant rate and the outer one is held still. At low speed the fluid simply goes round in circles, faster near the inner cylinder. This is the curved-wall version of plane Couette flow (L1-P02), and it also has an exact solution. Compute the velocity profile and the torque needed to keep the inner cylinder turning.

At higher speeds this flow becomes unstable and forms stacked ring vortices (Taylor vortices). This problem stays well below that point.

## Given data

| Item | Value | Unit |
|---|---|---|
| Inner radius R₁ | 0.5 | m |
| Outer radius R₂ | 1.0 | m |
| Inner cylinder angular velocity Ω | 1 (counter-clockwise) | rad/s |
| Outer cylinder | at rest | – |
| Density ρ | 1 | kg/m³ |
| Dynamic viscosity μ | 0.05 | Pa·s |
| Reynolds number ΩR₁(R₂ − R₁)ρ/μ | 5 | – |

Model a 2D cross-section (the cylinders are long, so end effects are ignored).

## Deliverables

1. The tangential velocity u_θ against r, compared with the exact solution.
2. The torque on the inner cylinder per metre of length.
3. A 3-mesh study for the torque.
4. Check that the radial velocity is zero (to solver precision) everywhere.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Tangential velocity against r** (F47, F03). Plot u_θ along a radius against the exact solution.
2. **PP2 · Torque on the inner cylinder** (F46). Report the moment on the inner wall about the axis, per metre of length.
3. **PP3 · Radial velocity is zero** (F09, F22). Show that the radial velocity is zero to solver precision.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Vectors in a rotating view** (F07). Velocity vectors coloured by tangential velocity.

</div>
<div class="q-aside">

![Schematic of the Rotating cylinder or Taylor–Couette problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l4p04-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L4-P04-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Torque:** within 1 % of the exact value. Why: a 20-cell gap gets within 0.3 %; a wrong rotating-wall setting (rad/s against rpm, wrong axis or sign) gives errors of tens of percent or the wrong sign.
- **u_θ at r = 0.75 m:** within 1 %.
- **Radial velocity:** below 1 % of ΩR₁ everywhere.

</div>

<p class="muted" style="font-size:13px">Torque is a moment about the cylinder axis: in most codes it is a "moment" report about the origin, z-component. Watch the units of the angular velocity in your rotating-wall panel.</p>

</div>
</div>
