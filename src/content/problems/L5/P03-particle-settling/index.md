---
type: problem
id: L5-P03
title: Particle settling (DPM)
level: 5
domain: [fluid, particles]
physics: [Lagrangian particles, Stokes drag, transient]
competencies: [C4, C5, C6, C7, C8]
topics: [discrete phase model, Lagrangian tracking, Stokes drag, terminal velocity, particle relaxation time, buoyancy, particle time step, one-way coupling, drag law]
time: 1-2 h
difficulty: 1
tracks: [C, S]
source: {name: "Exact solution for a sphere in Stokes flow released from rest (Stokes drag, gravity and buoyancy), derived on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page; the drag law of the solver is also integrated exactly (script included)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "icoUncoupledKinematicParcelFoam, two integration schemes × five time steps, OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "particles function object (solver functions) run with Foundation OpenFOAM v13 (cloud, 2026-12-09), both schemes and five time steps: same t63 as ESI once the release offset is removed."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L5P03_fluent_meshes.zip, label: "2D box 1 × 1 mm, 10×10 cells (any small domain of still water will do)", tracks: [C, S], type: Fluent .msh}
  - {file: L5P03_openfoam_ESI.zip, label: "Settling case, openfoam.com syntax (icoUncoupledKinematicParcelFoam, one parcel, sphereDrag + gravity)", tracks: [C, S], type: OpenFOAM case}
  - {file: L5P03_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun -solver functions with the particles function object)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L5P03_reference_data.zip, label: "Exact values, run results (velocity histories for all time steps and schemes)", tracks: [all], type: CSV}
check:
  - {key: v_terminal, label: "Terminal settling velocity (m/s)"}
  - {key: tau, label: "Time to reach 63.2 % of the terminal velocity (s)"}
related: [L5-P04]
---

<div class="q-grid">
<div>

**Problem.** A single small glass bead is released from rest in still water. It accelerates downwards until drag and buoyancy balance its weight, then falls at a constant terminal velocity. For a particle this small the flow around it is Stokes flow, and its whole motion has an exact solution. Track the particle with a Lagrangian (discrete phase) model and compare.

This is the first check of any particle-tracking setup: if a single particle in still fluid is wrong, nothing more complicated will be right.

## Given data

| Item | Value | Unit |
|---|---|---|
| Particle diameter d | 10 | µm |
| Particle density ρ_p | 2500 | kg/m³ |
| Water density ρ | 1000 | kg/m³ |
| Water dynamic viscosity μ | 1.0×10⁻³ | Pa·s |
| Gravity g | 9.81, downwards | m/s² |
| Initial particle velocity | 0 | m/s |
| Water | at rest, not affected by the particle (one-way coupling) | – |

Ignore the added-mass and history (Basset) forces; include buoyancy.

## Deliverables

1. The particle velocity against time, from release to terminal velocity, with the exact solution.
2. The terminal velocity, the particle Reynolds number at terminal velocity, and the time to reach 63.2 % of terminal velocity.
3. The effect of the particle time step: at least three time steps, from much smaller than the relaxation time to larger than it.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Particle track** (F52). Display the particle track coloured by velocity.
2. **PP2 · Velocity against time** (F52, F11). Export the particle velocity against time and plot it with the exact solution.
3. **PP3 · DPM summary** (F52). Read the particle summary report and check that every particle is accounted for.

</div>
<div class="q-aside">

![Schematic of the Particle settling (DPM) problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l5p03-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L5-P03-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Terminal velocity:** within 1 % of the exact Stokes value. Why: the drag laws in CFD codes reduce to Stokes drag at this Reynolds number (the one used here adds 0.15 %); 1 % catches a wrong diameter, density or buoyancy left out (which changes it by 67 %).
- **Time to 63.2 %:** within 5 % of the exact value. Why: it depends on resolving the acceleration, which takes only a few tens of microseconds; the band allows a reasonable particle time step.

</div>

<p class="muted" style="font-size:13px">The time scales here are microseconds. Work out the relaxation time before choosing a time step.</p>

</div>
</div>
