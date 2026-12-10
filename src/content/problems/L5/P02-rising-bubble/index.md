---
type: problem
id: L5-P02
title: Rising bubble (2D benchmark)
level: 5
domain: [fluid, multiphase]
physics: [two-phase flow, VOF, surface tension, transient, laminar]
competencies: [C4, C5, C6, C7, C8]
topics: [volume of fluid, interface capturing, surface tension, Eötvös number, circularity, centre of mass, rise velocity, capillary time step, spurious currents]
time: 4-6 h
difficulty: 3
tracks: [C, S]
source: {name: "FEATFLOW 2D bubble benchmark (Hysing, Turek et al.), test case 1, benchmark quantity files of the finest level of each group", url: "https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/bubble/bubble_reference.html"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Reference values computed from the opened benchmark data files (three groups agree to 0.2 % on rise velocity)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "interFoam on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09): inside the pass bands, but the rise velocity is 2 % low and does not converge towards the benchmark (see the Answer key). Run on v2606 pending."
  foundation: "incompressibleVoF case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: benchmark quantities within 0.0006 of ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L5P02_fluent_meshes.zip, label: "Box 1 × 2, uniform quads 40×80, 80×160, 160×320; zones bottom, top, sides", tracks: [C, S], type: Fluent .msh}
  - {file: L5P02_openfoam_ESI.zip, label: "Bubble case, openfoam.com syntax (interFoam, setAlphaField, benchmark quantities by function objects)", tracks: [C, S], type: OpenFOAM case}
  - {file: L5P02_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleVoF; initial circle and centroid scripts included)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L5P02_reference_data.zip, label: "Benchmark quantities derived from the reference files, run results, histories, GCI table, the post-processing script", tracks: [all], type: CSV / Python}
check:
  - {key: v_max, label: "Maximum rise velocity v_c"}
  - {key: y_c_t3, label: "Height of the centre of mass y_c at t = 3"}
  - {key: c_min, label: "Minimum circularity"}
related: [L5-P01, L5-P03]
---

<div class="q-grid">
<div>

**Problem.** A circular bubble starts at rest near the bottom of a closed box of liquid. Buoyancy lifts it; drag and surface tension resist; the bubble deforms into a cap shape as it rises. A group of codes computed this case to high accuracy for a published benchmark. Reproduce three of its quantities with an interface-capturing (VOF) model.

All quantities are dimensionless (any consistent units).

## Given data

| Item | Value |
|---|---|
| Domain | 1 wide, 2 high (2D) |
| Bubble at t = 0 | circle, radius 0.25, centre (0.5, 0.5), fluid at rest |
| Liquid (fluid 1) | ρ₁ = 1000, μ₁ = 10 |
| Bubble (fluid 2) | ρ₂ = 100, μ₂ = 1 |
| Gravity | g = 0.98, downwards |
| Surface tension | σ = 24.5 |
| Top and bottom walls | no slip |
| Side walls | free slip |
| Time | 0 to 3 |

This gives Re = ρ₁ $\sqrt{g}$ (2r)<sup>3/2</sup> / μ₁ = 35 and Eötvös number Eo = ρ₁ g (2r)² / σ = 10.

## Deliverables

For the bubble region (where the volume fraction of fluid 2 is 1; in VOF, weight each cell by it):

1. Rise velocity $v_{c}$ = ∫ v dA / ∫ dA over the bubble, against time; its maximum.
2. Centre of mass $y_{c}$ = ∫ y dA / ∫ dA, against time; its value at t = 3.
3. Circularity c = (perimeter of the circle with the bubble's area) / (bubble perimeter), against time; its minimum.
4. The bubble shape at t = 3, and a 3-mesh study.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Bubble shape** (F49, F18). Show the bubble interface at several times and at t = 3.
2. **PP2 · Centre of mass and rise velocity** (F51, F40). Compute y_c and v_c with volume integrals of the bubble phase, against time.
3. **PP3 · Animation** (F43). Animate the rise.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Velocity vectors around the bubble** (F07, F36). Vectors on top of the interface line.

</div>
<div class="q-aside">

![Schematic of the Rising bubble (2D benchmark) problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l5p02-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L5-P02-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Maximum rise velocity:** within 3 %.
- **$y_{c}$ at t = 3:** within 2 %.
- **Minimum circularity:** within 3 %.

Why: see the Answer key. In short, the benchmark codes agree to 0.2 %, but finite-volume VOF solvers deviate by a few per cent.

</div>

<p class="muted" style="font-size:13px">Surface tension sets a time-step limit of its own (the capillary limit): Δt below about √(ρ̄ Δx³ / (2πσ)), with ρ̄ the mean density. On fine meshes it is stricter than the Courant limit.</p>

</div>
</div>
