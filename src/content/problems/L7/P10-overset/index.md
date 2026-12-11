---
type: problem
id: L7-P10
title: Overset meshes (the move smoothing could not do)
level: 7
domain: [fluid]
physics: [laminar, incompressible, dynamic mesh, overset, transient]
competencies: [C3, C7, C8]
topics: [overset, chimera, component mesh, background mesh, donor cells, hole cutting, orphan cells, overlap, cellTypes, overPimpleDyMFoam, dynamicOversetFvMesh, rigid body motion, DFG benchmark]
time: 3-4 h
difficulty: 4
tracks: [C, S]
source: {name: "FEATFLOW, DFG flow around cylinder benchmark 2D-1 (Re = 20)", url: "https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/flow/dfg_benchmark1_re20.html"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: na, results: 0}
notes:
  answer: "DFG 2D-1 reference values from the FEATFLOW benchmark page (opened 2026-12-10)."
  fluent_paths: "Overset section anchors checked against the 2025 R2 help; dialog labels marked check where not confirmed."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "overPimpleDyMFoam (dynamicOversetFvMesh), cylinder still and moved by two radii, ESI v2412 (cloud, 2026-12-11). v2606 pending."
  foundation: "openfoam.org (v13/v14) has no overset method; not applicable."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L7P10_fluent_meshes.zip, label: "Background channel 2.2 m × 0.41 m (293×55, zones inlet, outlet, top, bottom) and component annulus R = 0.05–0.09 m (96×6, zones inner = cylinder, outer = overset boundary, centred at the origin: translate to (0.2, 0.2)); cylinder velocity profile", tracks: [C, S], type: Fluent .msh}
  - {file: L7P10_openfoam_ESI.zip, label: "cylinderMesh (component) and oversetCylinder (background, merge, zones, overPimpleDyMFoam)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P10_reference_data.zip, label: "Force histories, probes, cell types at t = 1 s and the summary of the four runs", tracks: [all], type: CSV}
check:
  - {key: cd, label: "Steady drag coefficient after the cylinder is back (–)"}
  - {key: dp, label: "Steady pressure difference p(0.15, 0.2) − p(0.25, 0.2) (Pa, ρ = 1)"}
related: [L7-P02, L7-P03, L4-P01]
---

<div class="q-grid">
<div>

**Problem.** In L7-P02, moving the cylinder by two radii made the smoothed mesh fold over. Overset (chimera) meshes avoid that: a small *component* mesh fits the cylinder and moves with it, rigidly, over a fixed *background* mesh. The solver blanks the background cells covered by the body (holes), and passes the solution between the two meshes by interpolation in the overlap.

Repeat the two-radius move of L7-P02 on an overset mesh: same channel, same flow (DFG 2D-1, Re = 20), cylinder moved up by 0.1 m and back. After the flow settles, the benchmark values must come back.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel, inflow, fluid | as L7-P02 (DFG 2D-1): 2.2 × 0.41, parabolic inflow with maximum 0.3, ν = 0.001, ρ = 1 | m, m/s, m²/s, kg/m³ |
| Cylinder | diameter 0.1, starts and ends at (0.2, 0.2) | m |
| Cylinder motion | y_c(t) = 0.2 + 0.1 sin²(πt/2) for 0 ≤ t ≤ 2 s, then at rest | m |
| Component mesh | annulus from the cylinder (R = 0.05) to R = 0.09, moving rigidly with it | m |
| Background mesh | the whole channel, fixed; cells about 0.0075 m near the cylinder, similar to the component cells at its edge | m |
| Run | to t = 8 s (C_D has settled by then; C_L takes longer) | s |

## Deliverables

1. C_D, C_L and Δp = p(0.15, 0.2) − p(0.25, 0.2) after the cylinder is back, for the moved cylinder and for the same overset mesh without motion.
2. The cell types at t = 1 s (cylinder at its highest): where are the holes, the interpolated (fringe) cells and the donors? Are there orphan cells?
3. How close does the component mesh come to the channel wall at t = 1 s, and why does it matter?
4. Compare with L7-P02: what did overset do that smoothing could not, and what does it cost?

## Post-processing exercises

How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Cell types** (F01). Contour the overset cell type at t = 0 and t = 1 s.
2. **PP2 · Drag and lift against time** (F46, F40). Monitor C_D and C_L through the move.
3. **PP3 · Is the overlap smooth?** (F01). Contour the pressure near the overset boundary at t = 1 s: no step should be visible.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Method check:** C_D after the move within 0.2 % of your own overset run without motion, and Δp within 0.5 %.
- **Steady C_D after the move:** within 2.5 % of the benchmark.
- **Steady Δp after the move:** within 8 % of the benchmark.

Why: see the Answer key. Overset interpolation adds an error of its own, larger on the coarse component mesh supplied, so the bands against the benchmark are wider than in L7-P02; the method check is the strict one.

</div>

</div>
</div>
