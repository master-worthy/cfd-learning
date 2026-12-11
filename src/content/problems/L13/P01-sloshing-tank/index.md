---
type: problem
id: L13-P01
title: Free sloshing in a rectangular tank
level: 13
domain: [fluid]
physics: [multiphase, VOF, free surface, transient, laminar]
competencies: [C5, C7, C8]
topics: [sloshing, standing wave, natural frequency, linear wave theory, dispersion relation, volume of fluid, free surface, patching an initial field, interface height, logarithmic decrement, numerical damping]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact linear natural frequency of the first sloshing mode, ω² = g k tanh(k h), derived on the Solution tab; the same result is in H. Lamb, Hydrodynamics (6th ed., 1932, art. 257) and O. M. Faltinsen & A. N. Timokha, Sloshing (2009, ch. 4)"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact linear-theory period, derived on the page (script included); amplitude and surface tension corrections are below 0.1 % and are quantified there."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "interFoam on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-11). v2606 run pending."
  foundation: "foamRun incompressibleVoF on the same three meshes, Foundation OpenFOAM v13 (cloud, 2026-12-11): periods equal to ESI within 0.0001 s."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L13P01_fluent_meshes.zip, label: "Tank 1 m × 0.8 m, 40×32 and 80×64 quads; zones floor, leftWall, rightWall, atmosphere", tracks: [C, S], type: Fluent .msh}
  - {file: L13P01_openfoam_ESI.zip, label: "Sloshing tank, openfoam.com syntax (interFoam, init_alpha.py for the cosine surface, interfaceHeight monitor)", tracks: [C, S], type: OpenFOAM case}
  - {file: L13P01_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleVoF)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L13P01_reference_data.zip, label: "Exact values, surface-height histories and run summaries, the scripts", tracks: [all], type: CSV / Python}
check:
  - {key: T, label: "Sloshing period of the first mode (s)"}
related: [L5-P01, L5-P02, L7-P14]
---

<div class="q-grid">
<div>

**Problem.** Liquid in a partly filled tank has natural frequencies. If the tank is shaken near one of them (a road tanker braking, a ship rolling, a rocket's propellant tank during a manoeuvre), the liquid sloshes violently and the loads on the walls and on the vehicle become large. So the first thing to know about any tank is its lowest sloshing frequency.

Water in a 2D rectangular tank starts at rest with its surface tilted into the shape of the first sloshing mode, then is released. Compute the free oscillation and find its period.

## Given data

| Item | Value | Unit |
|---|---|---|
| Tank | width L = 1, height 0.8, 2D, open top | m |
| Still-water depth h | 0.5 | m |
| Initial surface | η(x) = h + a cos(π x / L), a = 0.02, fluid at rest | m |
| Water | ρ = 998.2 kg/m³, ν = 1 × 10⁻⁶ m²/s | – |
| Air | ρ = 1 kg/m³, ν = 1.48 × 10⁻⁵ m²/s | – |
| Surface tension | 0.07 | N/m |
| Gravity | 9.81, downwards | m/s² |
| Walls and floor | no-slip | – |
| Time to simulate | 6 (about five periods) | s |

## Deliverables

1. The surface elevation at the left wall against time.
2. The period of the oscillation, averaged over the whole run.
3. A mesh study on at least two meshes (three for OpenFOAM).
4. The logarithmic decrement of the wall elevation, and a comment on where the damping comes from.

## Post-processing exercises

1. **PP1 · Free-surface snapshots** (F20). Contours of the water volume fraction at t = 0, T/4, T/2 and T.
2. **PP2 · Surface elevation at the wall** (F40, O26). Deliverable 1.
3. **PP3 · Velocity field at T/4** (F21). Vectors at t ≈ T/4, when the surface is flat and the velocity largest.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Period:** within 1 % of the exact value. Why: the linear-theory period is exact to better than 0.1 % for this small amplitude; a VOF solver resolves it within a fraction of a percent on a modest mesh. A larger error means the depth, the tank width or gravity is wrong, or the mesh is too coarse to carry the 20 mm amplitude.
- **Damping:** reported, not graded. Viscous damping in a tank this size is very small; most of what you see is numerical.

</div>

<p class="muted" style="font-size:13px">Measure the period from the zero crossings of η − h over the whole record, not from one peak: one period carries the error of a single time step and of the start.</p>

</div>
</div>
