---
type: problem
id: L7-P02
title: Smoothing methods (cylinder moved out and back)
level: 7
domain: [fluid]
physics: [laminar, incompressible, dynamic mesh, transient]
competencies: [C3, C7, C8]
topics: [dynamic mesh, smoothing, spring smoothing, diffusion smoothing, linearly elastic solid smoothing, radial basis function smoothing, smoothing from reference position, boundary layer smoothing, mesh quality, displacementLaplacian, diffusivity, inverseDistance, displacementSBRStress, DFG benchmark]
time: 3-4 h
difficulty: 3
tracks: [C, S]
source: {name: "FEATFLOW, DFG flow around cylinder benchmark 2D-1 (Re = 20)", url: "https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/flow/dfg_benchmark1_re20.html"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "DFG 2D-1 reference values from the FEATFLOW benchmark page (opened 2026-12-10)."
  fluent_paths: "Smoothing labels checked against the 2025 R2 help where marked; the rest wait for the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "pimpleFoam with displacementLaplacian (three diffusivities) and displacementSBRStress, ESI v2412 (cloud, 2026-12-10). v2606 pending."
  foundation: "foamRun incompressibleFluid, static and uniform-diffusivity runs, Foundation v13 (cloud, 2026-12-10)."
fluent_student_ok: true
added: 2026-12-10
downloads:
  - {file: L7P02_fluent_meshes.zip, label: "DFG channel with the cylinder at (0.2, 0.2), the L4-P01 meshes (16 800 and 37 800 cells); zones inlet, outlet, walls, cylinder; transient profile of the cylinder velocity", tracks: [C, S], type: Fluent .msh}
  - {file: L7P02_openfoam_ESI.zip, label: "movingCylinder, openfoam.com syntax (displacementLaplacian, table-driven cylinder displacement, pimpleFoam)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P02_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (mover motionSolver, foamRun incompressibleFluid)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L7P02_reference_data.zip, label: "Force histories, mesh-quality reports and summary tables of all runs", tracks: [all], type: CSV}
check:
  - {key: cd, label: "Steady drag coefficient after the cylinder is back (–)"}
  - {key: dp, label: "Steady pressure difference p(0.15, 0.2) − p(0.25, 0.2) (Pa, ρ = 1)"}
related: [L4-P01, L7-P01, L7-P03]
---

<div class="q-grid">
<div>

**Problem.** Smoothing moves the mesh nodes without changing how they are connected. Fluent offers several smoothing methods and OpenFOAM several *diffusivities*: they differ in how the motion of a boundary spreads into the mesh, and so in how good the cells stay. Compare them on a case with a published answer.

Take the steady DFG benchmark 2D-1: laminar flow at Re = 20 past a cylinder in a channel (the geometry of L4-P01). Start from the steady flow with the cylinder at its benchmark position. Lift the cylinder by one radius and bring it back, then wait for the flow to settle. The cylinder ends where it started, so the steady drag, lift and pressure difference must be the benchmark values again. What differs between the methods is how bad the cells get on the way, and whether the mesh comes back to the one you started with.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel | 2.2 × 0.41; cylinder of diameter 0.1 centred at (0.2, 0.2) | m |
| Inflow | parabolic, u = 4 U_m y (0.41 − y)/0.41², U_m = 0.3 (mean 0.2) | m/s |
| Walls and cylinder | no slip | – |
| Outlet | gauge pressure 0 | Pa |
| ν, ρ | 0.001 m²/s, 1 kg/m³ (Re = 0.2 × 0.1 / 0.001 = 20) | – |
| Cylinder motion | y_c(t) = 0.2 + 0.05 sin²(πt/2) for 0 ≤ t ≤ 2 s, then at rest at y_c = 0.2 | m |
| Run | from rest (or from the steady solution) to t = 20 s | s |

## Deliverables

1. The steady drag coefficient C_D, lift coefficient C_L and pressure difference Δp = p(0.15, 0.2) − p(0.25, 0.2) after the cylinder is back, for at least three smoothing methods, and for the same mesh without motion.
2. For each method, the worst cell quality at t = 1 s (highest position): maximum skewness and maximum non-orthogonality (Fluent: orthogonal quality and skewness).
3. Is the mesh at t = 20 s the same as at t = 0? Compare the quality reports.
4. Repeat the best and the worst method with a move of 0.1 m (two radii). What breaks first?

## Post-processing exercises

How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Mesh at the top of the move** (F48). Display the mesh near the cylinder at t = 1 s for each method, side by side.
2. **PP2 · Drag and lift against time** (F46, F40). Monitor C_D and C_L through the move and the return to steady state.
3. **PP3 · Cell quality field** (F01). Contour the cell skewness (Fluent) or non-orthogonality (OpenFOAM) at t = 1 s.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Steady C_D after the move:** within 1 % of the benchmark.
- **Steady Δp after the move:** within 2 %.
- **Method check:** C_D after the move within 0.1 % of your own run without motion.

Why: on the 4 200-cell mesh of L4-P01 the reference runs are within 0.3 % of the benchmark, and the moved runs equal the static ones to 0.01 %.

</div>

<p class="muted" style="font-size:13px">C_D and C_L use the mean inflow velocity 0.2 m/s and the diameter 0.1 m (per metre of depth), as in the benchmark.</p>

</div>
</div>
