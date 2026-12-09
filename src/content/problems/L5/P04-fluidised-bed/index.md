---
type: problem
id: L5-P04
title: Liquid-fluidised bed (Eulerian two-fluid model)
level: 5
domain: [fluid, particles]
physics: [Eulerian multiphase, two-fluid model, interphase drag, transient, granular]
competencies: [C4, C5, C6, C7, C8]
topics: [Eulerian-Eulerian, two-fluid model, fluidised bed, Wen-Yu drag, bed expansion, Richardson-Zaki, minimum fluidisation, volume fraction, packing limit, kinematic waves, bed pressure drop]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact steady state and start-up of the two-fluid model with the Wen-Yu drag law (force balance and kinematic-wave argument), derived on the Solution tab and computed by tools/l5p04_exact.py. No published benchmark used"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pending, results: 0}
notes:
  answer: "Exact solution of the model equations derived on the page (script included). Chosen instead of a published bubble-column or fluidised-bed benchmark so the answer is exact; reversible, see DECISIONS.md."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "twoPhaseEulerFoam, 3 meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Run on v2606 pending."
  foundation: "Not prepared yet."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L5P04_fluent_meshes.zip, label: "Column 0.05 × 0.6 m, one cell across, 60 and 120 cells high; zones inlet, outlet, walls", tracks: [C, S], type: Fluent .msh}
  - {file: L5P04_openfoam_ESI.zip, label: "Fluidised-bed column, openfoam.com syntax (twoPhaseEulerFoam, Wen-Yu drag, phase pressure near packing)", tracks: [C, S], type: OpenFOAM case}
  - {file: L5P04_reference_data.zip, label: "Exact values, run results, GCI table, bed-height and pressure histories, the exact-solution and GCI scripts", tracks: [all], type: CSV / Python}
check:
  - {key: alpha_d, label: "Solid volume fraction in the fluidised bed, steady state (–)"}
  - {key: dp_bed, label: "Pressure drop across the column minus the liquid's hydrostatic head, steady state (Pa)"}
related: [L5-P03, L5-P02]
---

<div class="q-grid">
<div>

**Problem.** A column of still water holds a packed layer of glass beads. Water is now pumped in at the bottom, faster than needed to lift the beads. The bed expands until the drag on each bead balances its weight less buoyancy, then stays put. How dense is the expanded bed, how tall is it, what pressure drop does it cause, and how long does it take to get there?

Model both the water and the beads as interpenetrating continua (the Eulerian two-fluid model). For the drag law given below, the steady bed and even the start-up have exact answers, so this is a clean test of a multiphase setup before trying a bubbling bed or a bubble column.

## Given data

| Item | Value | Unit |
|---|---|---|
| Column | 0.05 wide, 0.6 tall (treat as 1D: one cell across, frictionless side walls) | m |
| Water | ρ<sub>c</sub> = 1000, μ<sub>c</sub> = 0.001 | kg/m³, Pa s |
| Glass beads | ρ<sub>d</sub> = 2500, diameter d = 1 | kg/m³, mm |
| Initial packed bed | 0.2 m high, solid fraction 0.6 (0.12 m³ of beads per m² of column) | – |
| Water inflow (superficial) | U<sub>0</sub> = 0.04, at the bottom | m/s |
| Gravity | 9.81 | m/s² |
| Packing limit | 0.62 | – |

Drag (Wen–Yu): the force on the beads per unit volume is K (u<sub>c</sub> − u<sub>d</sub>), with K = ¾ C<sub>D</sub> α<sub>c</sub> α<sub>d</sub> ρ<sub>c</sub> |u<sub>c</sub> − u<sub>d</sub>| α<sub>c</sub><sup>−2.65</sup> / d, C<sub>D</sub> = 24 [1 + 0.15 Re<sub>s</sub><sup>0.687</sup>] / Re<sub>s</sub>, Re<sub>s</sub> = α<sub>c</sub> ρ<sub>c</sub> d |u<sub>c</sub> − u<sub>d</sub>| / μ<sub>c</sub> (u are the phase velocities, α the volume fractions). No lift, no turbulence, no wall friction.

## Deliverables

1. The steady solid fraction in the bed and the bed height.
2. The steady pressure drop across the column, minus the hydrostatic head of water over the full 0.6 m.
3. The bed height against time during the start-up, and the time to full expansion.

</div>
<div class="q-aside">

![Schematic of the Liquid-fluidised bed (Eulerian two-fluid model) problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l5p04-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L5-P04-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Solid fraction in the bed:** within 1 %.
- **Pressure drop:** within 1 %.

Why: both follow exactly from the model. The bed height and the start-up are compared on the Answer key but not graded.

</div>

<p class="muted" style="font-size:13px">Hint: in a steady bed with the beads at rest, the pressure gradient carries the weight of the whole mixture.</p>

</div>
</div>
