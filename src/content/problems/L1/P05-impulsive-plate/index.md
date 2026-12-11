---
type: problem
id: L1-P05
title: "Impulsively started plate (Stokes' first problem)"
level: 1
domain: [fluid]
physics: [laminar, transient, incompressible]
competencies: [C1, C3, C6]
topics: [first transient run, time step, time-step study, similarity solution, erfc, wall shear stress, periodic boundary]
time: 1.5 h
difficulty: 1
tracks: [C, S]
source: {name: "Exact similarity solution u/U0 = erfc(y / 2√(νt)) (Stokes' first problem), derived on the Solution tab and computed by tools/batch3_exact.py"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: pass, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page (script included)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "pimpleFoam mesh and time-step studies on ESI v2606rc2 (owner's laptop, 2026-12-11): all graded values inside the pass bands on the reference settings."
  foundation: "Same runs on Foundation v14 (owner's laptop, 2026-12-11): identical to ESI to every printed digit."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L1P05_fluent_meshes.zip, label: "Strip 0.1 × 1 m, 2 × 100 and 2 × 200 cells; zones inlet, outlet (make them periodic), top, bottom", tracks: [C, S], type: Fluent .msh}
  - {file: L1P05_openfoam_ESI.zip, label: "Strip case, openfoam.com syntax (pimpleFoam, cyclic sides)", tracks: [C, S], type: OpenFOAM case}
  - {file: L1P05_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun, incompressibleFluid)", tracks: [C, S], type: OpenFOAM case}
  - {file: L1P05_reference_data.zip, label: "Exact values, run results, the exact-solution and plotting scripts", tracks: [all], type: CSV / Python}
check:
  - {key: u_y01_t1, label: "u at y = 0.1 m, t = 1 s (m/s)"}
  - {key: u_y02_t1, label: "u at y = 0.2 m, t = 1 s (m/s)"}
  - {key: tau_t1, label: "Wall shear stress magnitude at t = 1 s (Pa)"}
related: [L1-P02, L1-P06, L4-P01]
---

<div class="q-grid">
<div>

**Problem.** A large flat plate lies under a layer of fluid at rest. At t = 0 it is jerked into motion and slides at a constant 1 m/s in its own plane. Momentum diffuses up into the fluid, and a growing layer is dragged along. How fast does the layer grow, and what force does the plate feel?

This is your **first transient run**. The physics is one-dimensional (nothing changes along the plate), and it has an exact answer, so every error you see comes from the time step and the mesh.

## Given data

| Item | Value | Unit |
|---|---|---|
| Plate | at y = 0, moves at U₀ = 1 in +x from t = 0 | m/s |
| Fluid | ρ = 1, μ = 0.01 (ν = 0.01) | kg/m³, kg/(m·s) |
| Initial state | at rest everywhere | – |
| Domain | strip 0.1 m wide (x), 1 m high (y), periodic in x | m |
| Top boundary (y = 1 m) | no shear (slip) | – |
| Simulated time | 0 to 2 s | s |

The 1 m height stands in for an infinitely deep fluid: by t = 2 s the moving layer is about 0.5 m thick, so the top does not matter. Check that claim with the exact solution.

## Deliverables

1. Velocity profiles u(y) at t = 0.25, 0.5, 1 and 2 s, on one plot.
2. u at y = 0.1 m and y = 0.2 m at t = 1 s.
3. The wall shear stress at t = 1 s, and how it varies with time.
4. A time-step study: the same mesh with three time steps. Which deliverables change, and which barely do?
5. A mesh study on three meshes at the smallest time step.

## Post-processing exercises

Do these once your run has finished. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Profiles at several saved times** (F45). Plot u against y along a vertical line at four times.
2. **PP2 · Wall shear history** (F40). Write the wall shear stress to a report file every time step and plot it against time.
3. **PP3 · Similarity collapse** (F23). Plot u/U₀ against η = y/(2√(νt)) for all four times: they should fall on one curve.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **u at y = 0.1 and 0.2 m, t = 1 s:** within 1 % of the exact values (absolute 0.005 m/s at y = 0.2 m). Why: a 100-cell mesh with a second-order time scheme and Δt = 0.0125 s is well inside this; a first-order scheme with a large step, or a missed transient setting, is not.
- **Wall shear at t = 1 s:** within 2 %. Why: it is a gradient at the wall, the quantity a coarse mesh gets wrong first.

</div>

<p class="muted" style="font-size:13px">Stokes solved this in 1851. The same erfc solution describes heat conduction into a suddenly heated wall, which is why heat-transfer texts call it the "semi-infinite solid".</p>

</div>
</div>
