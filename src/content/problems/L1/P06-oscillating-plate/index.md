---
type: problem
id: L1-P06
title: "Oscillating plate (Stokes' second problem)"
level: 1
domain: [fluid]
physics: [laminar, transient, incompressible, periodic]
competencies: [C1, C3, C6]
topics: [periodic steady state, start-up transient, phase lag, penetration depth, time-dependent boundary condition, profile, cycle-to-cycle convergence]
time: 2 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact periodic solution u/U0 = exp(−η) sin(ωt − η), η = y/δ, δ = √(2ν/ω) (Stokes' second problem), derived on the Solution tab and computed by tools/batch3_exact.py"}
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
  - {file: L1P06_fluent_meshes.zip, label: "Strip 0.1 × 0.5 m, 2 × 200 and 2 × 400 cells; zones inlet, outlet (make them periodic), top, bottom; plate velocity profile file", tracks: [C, S], type: Fluent .msh}
  - {file: L1P06_openfoam_ESI.zip, label: "Strip case, openfoam.com syntax (pimpleFoam, plate velocity from a table)", tracks: [C, S], type: OpenFOAM case}
  - {file: L1P06_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun, incompressibleFluid)", tracks: [C, S], type: OpenFOAM case}
  - {file: L1P06_reference_data.zip, label: "Exact values, run results, the exact-solution and plotting scripts", tracks: [all], type: CSV / Python}
check:
  - {key: amp_y01, label: "Velocity amplitude at y = 0.1 m, as a fraction of U0"}
  - {key: lag_y01, label: "Phase lag of u at y = 0.1 m behind the plate (degrees)"}
  - {key: tau_amp, label: "Wall shear stress amplitude (Pa)"}
related: [L1-P05, L4-P01]
---

<div class="q-grid">
<div>

**Problem.** The plate of [L1-P05](../l1-p05/) now slides back and forth: its velocity is U₀ sin(ωt), starting from rest at t = 0. The fluid near the plate follows, but each layer further up moves less and later. After a few cycles the motion repeats itself every period. How far up does the oscillation reach, and how late does it arrive?

The new skills: a **boundary condition that changes with time**, and deciding when a periodic flow has **forgotten how it started**.

## Given data

| Item | Value | Unit |
|---|---|---|
| Plate velocity | u = U₀ sin(ωt), U₀ = 1, ω = 2π (period 1 s) | m/s, rad/s |
| Fluid | ρ = 1, μ = 0.01 (ν = 0.01) | kg/m³, kg/(m·s) |
| Initial state | at rest | – |
| Domain | strip 0.1 m wide, 0.5 m high, periodic in x | m |
| Top boundary (y = 0.5 m) | no shear (slip) | – |
| Simulated time | 10 periods (0 to 10 s) | s |

## Deliverables

1. Velocity profiles at four phases of the 10th cycle (ωt = 0°, 90°, 180°, 270°).
2. The amplitude and phase lag of u at y = 0.1 m in the 10th cycle.
3. The amplitude of the wall shear stress, and its phase relative to the plate velocity.
4. The amplitude at y = 0.1 m cycle by cycle: after how many cycles is it within 1 % of its final value?
5. Mesh and time-step studies for deliverable 2.

## Post-processing exercises

The codes in brackets point to the [post-processing map](../../methods/post-processing/).

1. **PP1 · Point monitor over time** (F17, F40). Monitor u at y = 0.1 m every time step; read amplitude and phase from the last cycle.
2. **PP2 · Profiles at chosen phases** (F45). Save data four times in the last cycle and plot the profiles together.
3. **PP3 · Envelope** (F04). Plot ±exp(−y/δ) on the profile plot from exported data.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Amplitude at y = 0.1 m:** within 2 % of the exact value. **Phase lag:** within 2°. Why: 20 cells per penetration depth and 160 steps per period are within both; an unconverged start-up or a first-order time scheme with large steps is not.
- **Wall shear amplitude:** within 3 %. Why: it converges only to first order with the mesh (Results tab); 18 cells per δ give 1.6 %.

</div>

<p class="muted" style="font-size:13px">The same solution describes how the daily temperature swing penetrates into soil, and the "Stokes layer" on any oscillating body.</p>

</div>
</div>
