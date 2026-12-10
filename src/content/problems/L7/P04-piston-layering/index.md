---
type: problem
id: L7-P04
title: Piston in a closed tube (dynamic layering)
level: 7
domain: [fluid]
physics: [inviscid, compressible, dynamic mesh, transient, shock]
competencies: [C5, C6, C7, C8]
topics: [dynamic mesh, dynamic layering, height based layering, ratio based layering, split factor, collapse factor, rigid body motion, profile, isentropic compression, piston-driven shock, Rankine-Hugoniot, displacementLaplacian]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact: isentropic relation and the piston-driven shock (Rankine–Hugoniot), derived on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solutions derived on the page."
  fluent_paths: "Layering labels checked against the 2025 R2 help where marked; the rest wait for the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "rhoPimpleFoam with a stretching mesh (displacementLaplacian), 5 runs, ESI v2412 (cloud, 2026-12-10). OpenFOAM does not layer here; see the Solution tab. v2606 pending."
  foundation: "foamRun fluid with the motionSolver mover, 5 runs, Foundation v13 (cloud, 2026-12-10)."
fluent_student_ok: true
added: 2026-12-10
downloads:
  - {file: L7P04_fluent_meshes.zip, label: "Tube 1 m × 0.01 m, 200×2 and 400×2 quads; zones piston, endwall (walls), sides (symmetry); transient profiles of the piston velocity for both runs", tracks: [C, S], type: Fluent .msh}
  - {file: L7P04_openfoam_ESI.zip, label: "slowPiston and shockPiston, openfoam.com syntax (rhoPimpleFoam, displacementLaplacian, piston position table)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P04_openfoam_Foundation.zip, label: "The same cases in openfoam.org syntax (foamRun fluid, mover motionSolver)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L7P04_reference_data.zip, label: "Exact values, error tables, histories and final profiles of all runs", tracks: [all], type: CSV}
check:
  - {key: p_slow, label: "Run 1: mean pressure in the tube after the stroke (kPa)"}
  - {key: T_slow, label: "Run 1: mean temperature after the stroke (K)"}
  - {key: p_shock, label: "Run 2: pressure on the piston face (kPa)"}
  - {key: x_shock, label: "Run 2: shock position at t = 1.5 ms (m)"}
related: [L7-P01, L4-P02, L7-P05]
---

<div class="q-grid">
<div>

**Problem.** In engines, compressors and pumps a wall travels a long way into the fluid. Stretching the cells (L7-P01) stops working when the cells next to the piston get squeezed to a fraction of their size. **Dynamic layering** keeps the cells next to the moving wall at a set height instead: it removes a row of cells when that row gets too thin and adds one when it gets too thick.

A piston compresses air in a closed tube. Check the layered mesh on two runs with exact answers: a slow stroke that halves the volume (isentropic compression), and a piston started suddenly, which drives a shock wave down the tube.

## Given data

| Item | Value | Unit |
|---|---|---|
| Tube | length 1 (piston starts at x = 0, closed end at x = 1); 1D flow (model it as a 2D strip with symmetry sides) | m |
| Gas | air, ideal gas, M = 28.96 kg/kmol, c_p = 1004.5 J/(kg K) (γ = 1.4), inviscid | – |
| Initial state | at rest, p₀ = 100 kPa, T₀ = 300 K | – |
| Walls | adiabatic | – |
| Run 1 (slow stroke) | x_p(t) = 0.25 (1 − cos(πt/0.05)) for t ≤ 0.05 s, then at rest; run to 0.06 s | m |
| Run 2 (sudden start) | piston at 100 m/s from t = 0; run to 1.5 ms | m/s |

## Deliverables

1. Run 1: the mean pressure and mean temperature in the tube after the stroke, and the mean pressure against time.
2. Run 2: the pressure on the piston face, and the pressure along the tube at t = 1.5 ms. Where is the shock?
3. Run 2 on two or three meshes: how sharp is the shock, and does its position converge?
4. Check that the mass in the tube stays constant in both runs.

## Post-processing exercises

How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Watch the layers** (F48). Display the mesh at several times in run 1 and count the cell rows.
2. **PP2 · Mean pressure against time** (F46, F40). Monitor the volume-average pressure and overlay the isentropic curve.
3. **PP3 · Pressure along the tube** (F47, F02). Plot p along the tube at t = 1.5 ms in run 2 and overlay the exact step.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Run 1, mean p and T:** within 0.5 %.
- **Run 2, piston pressure:** within 1 %.
- **Run 2, shock position:** within 0.02 m (four 200-mesh cells).

Why: the reference runs are within 0.02 % (run 1), 0.04 % (piston pressure) and 4 mm (shock, 200 cells).

</div>

</div>
</div>
