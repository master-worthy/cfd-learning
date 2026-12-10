---
type: problem
id: L7-P01
title: Piston in a channel (first deforming mesh)
level: 7
domain: [fluid]
physics: [laminar, incompressible, dynamic mesh, transient]
competencies: [C6, C7, C8]
topics: [dynamic mesh, deforming mesh, smoothing, diffusion smoothing, rigid body motion, profile, geometric conservation law, mesh preview, displacementLaplacian, moving wall]
time: 1-2 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact plug-flow solution, derived on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page."
  fluent_paths: "Dynamic mesh labels checked against the 2025 R2 help where marked; the rest wait for the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "pimpleFoam with displacementLaplacian mesh motion, five runs, OpenFOAM ESI v2412 (cloud, 2026-12-10). v2606 run pending."
  foundation: "foamRun incompressibleFluid with the motionSolver mover, five runs, Foundation OpenFOAM v13 (cloud, 2026-12-10): same results as ESI to 4 digits."
fluent_student_ok: true
added: 2026-12-10
downloads:
  - {file: L7P01_fluent_meshes.zip, label: "Channel 2 m × 0.5 m, 40×10, 80×20 and 160×40 quads; zones piston (wall), outlet (pressure-outlet), top and bottom (walls); transient profile of the piston velocity", tracks: [C, S], type: Fluent .msh}
  - {file: L7P01_openfoam_ESI.zip, label: "Piston channel, openfoam.com syntax (dynamicMotionSolverFvMesh, displacementLaplacian, oscillatingDisplacement, pimpleFoam)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P01_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (mover motionSolver, foamRun incompressibleFluid)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L7P01_reference_data.zip, label: "Error tables, probe and piston-pressure histories of all runs", tracks: [all], type: CSV}
check:
  - {key: u_probe, label: "Velocity u at (1.5, 0.25) m at t = 1.125 s (m/s)"}
  - {key: p_piston, label: "Gauge pressure on the piston face at t = 1.125 s (Pa)"}
related: [L4-P05, L1-P02]
---

<div class="q-grid">
<div>

**Problem.** This is the first problem of the dynamic mesh level. Before using smoothing, layering or remeshing on a real geometry, check what a moving mesh does on a flow whose answer you know exactly.

A piston closes the left end of a straight channel and oscillates back and forth. The right end is open. The fluid is incompressible and the channel walls are frictionless (slip), so the whole column of fluid moves with the piston like a solid plug. The cells between the piston and the outlet must stretch and squeeze as the piston moves: the mesh deforms, but the answer does not depend on it. Any difference from the exact answer is an error of the moving-mesh method.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel | length L = 2 (piston at rest position x = 0, outlet at x = 2), height 0.5 | m |
| Piston position | x_p(t) = a sin(ωt), a = 0.25, ω = 2π (period 1 s) | m, rad/s |
| Channel walls | slip (zero shear) | – |
| Outlet | gauge pressure 0 | Pa |
| Density ρ | 1 | kg/m³ |
| Kinematic viscosity ν | 0.01 | m²/s |
| Initial condition | u = aω everywhere (the exact value at t = 0) | m/s |
| Run | 2 periods (t = 0 to 2 s) | s |

The fluid region deforms (the mesh nodes move by smoothing); the piston moves as a rigid body; the outlet stays fixed.

## Deliverables

1. The velocity at the point (1.5, 0.25) m and the pressure on the piston face against time, for two periods.
2. Their values at t = 1.125 s.
3. The largest error over the second period on three meshes (refine the time step with the mesh). What order do you see?
4. Repeat one run with a first-order (Euler) time scheme. How much larger is the error?

## Post-processing exercises

Do these once your run has finished. How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Preview the mesh motion** (F48). Before solving, move the mesh alone through one period and display it at the extreme piston positions.
2. **PP2 · Velocity and pressure against time** (F46, F40). Monitor the probe velocity and the piston pressure during the run and overlay the exact curves.
3. **PP3 · Is the flow uniform?** (F47, F02). Plot u along the channel centre line at one time: it should be flat.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **u at the probe, t = 1.125 s:** within 0.5 %.
- **Piston pressure, t = 1.125 s:** within 2 %.

Why: on the 80 × 20 mesh with Δt = 0.005 s the reference runs are within 0.04 % (velocity) and 0.4 % (pressure). A broken mesh motion (wrong zone types, a frozen outlet, a missing mesh-flux correction) gives errors of several per cent.

</div>

<p class="muted" style="font-size:13px">Pressure here is gauge pressure; with ρ = 1 kg/m³ it equals OpenFOAM's kinematic p in m²/s².</p>

</div>
</div>
