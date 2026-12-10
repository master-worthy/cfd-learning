---
type: problem
id: L6-P02
title: Mixing in a laminar T-junction
level: 6
domain: [fluid, species]
physics: [species transport, mixing, steady, laminar, incompressible]
competencies: [C4, C5]
topics: [mass fraction, mixing-cup average, mass-weighted average, area-weighted average, species conservation, coefficient of variation, Schmidt number, two-step solution]
time: 3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact value from the species mass balance, derived on the Solution tab; mixing quality reported from the reference runs (no exact value)"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Graded value is exact (mass balance)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "simpleFoam then scalarTransportFoam on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Two-stage case for v13/v14 (incompressibleFluid, then scalarTransport on the frozen flow) run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: identical to ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L6P02_fluent_meshes.zip, label: "T-junction meshes, cell size 0.05 and 0.025 m, the same as the OpenFOAM runs; zones inletMain, inletBranch, outlet, walls", tracks: [C, S], type: Fluent .msh}
  - {file: L6P02_openfoam_ESI.zip, label: "T-junction case, openfoam.com syntax (simpleFoam, then scalarTransportFoam on the same flux)", tracks: [C, S], type: OpenFOAM case}
  - {file: L6P02_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleFluid, then solver functions + scalarTransport)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L6P02_reference_data.zip, label: "Exact value, run results, GCI table, the post-processing script", tracks: [all], type: CSV / Python}
check:
  - {key: c_out_mw, label: "Mixing-cup (mass-flow-weighted) mass fraction of A at the outlet"}
related: [L6-P01, L1-P02]
---

<div class="q-grid">
<div>

**Problem.** A side branch joins a main channel at a right angle. The branch carries species A, the main channel carries none. Downstream you want to know two things: the average concentration that leaves, and how well the two streams have mixed by the outlet.

The first has an exact answer that does not depend on the mesh, so it tests the set-up and the way you average. The second has no exact answer; it tests whether you can show that your result is converged.

## Given data

| Item | Value | Unit |
|---|---|---|
| Main channel | width 1, from x = −3 to x = 6 (2D) | m |
| Branch | width 0.5, joins from below at 0 ≤ x ≤ 0.5, inlet at y = −2 | m |
| Main inlet (x = −3) | uniform 1 m/s in +x; mass fraction of A = 0 | – |
| Branch inlet (y = −2) | uniform 1 m/s in +y; mass fraction of A = 1 | – |
| Outlet (x = 6) | pressure outlet, zero gradient for A | – |
| Walls | no slip; impermeable to A | – |
| Kinematic viscosity ν | 0.02 (Re = 50 on the main channel) | m²/s |
| Binary diffusion coefficient D | 0.002 (Sc = 10) | m²/s |

Density is constant and A is dilute: it does not change the flow.

## Deliverables

1. The velocity field and the contours of the mass fraction of A.
2. The outlet mass fraction of A averaged two ways: weighted by mass flow (mixing-cup) and weighted by area. Say which one a mass balance can check and why they differ.
3. The outlet profile of A and a measure of mixing quality (the coefficient of variation), with a 3-mesh study.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Velocity and mass fraction with overlay** (F36, F54). Contours of the mass fraction with velocity vectors on top.
2. **PP2 · Mass-weighted against area-weighted outlet value** (F35, F13). Report both averages of the mass fraction at the outlet.
3. **PP3 · Mixing quality** (F55). Report the coefficient of variation (or uniformity index) of A on the outlet.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Histogram of outlet mass fraction** (F57). A histogram of A on the outlet.
- **E2 · Export to VTK** (O30). Export the case for another viewer.

</div>
<div class="q-aside">

![Schematic of the Mixing in a laminar T-junction problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l6p02-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L6-P02-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Mixing-cup outlet mass fraction:** within 0.5 % of the exact value. Why: a conservative finite-volume solver gets it to round-off on any converged mesh, so a larger error means a set-up or reporting mistake (wrong average, wrong inlet value, unconverged scalar).
- **Mixing quality:** no exact value; report it with its GCI.

</div>

<p class="muted" style="font-size:13px">The two-step method (flow first, then the scalar on the frozen flow) is valid only because A does not change the density or the viscosity.</p>

</div>
</div>
