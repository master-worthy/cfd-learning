---
type: problem
id: L3-P05
title: Radiation in a square enclosure
level: 3
domain: [heat]
physics: [thermal radiation, surface-to-surface, steady]
competencies: [C4, C5, C6]
topics: [view factor, crossed-string method, black body, discrete ordinates, ray effect, angular discretisation, radiosity, net radiation method, transparent medium]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact 2D view factors (crossed strings and the strip-to-strip formula), derived on the Solution tab and computed by tools/l3p05_exact.py"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page (script included)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "fvDOM (discrete ordinates) with 4 to 128 rays and 20² to 160² cells, OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Case for v13/v14 (fluid module with flow no, radiation fvModel) run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on every mesh and ray count: identical to ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L3P05_fluent_meshes.zip, label: "Square 1 × 1 m, 40² and 80² cells; zones bottom (hot), top, sides", tracks: [C, S], type: Fluent .msh}
  - {file: L3P05_openfoam_ESI.zip, label: "Enclosure case, openfoam.com syntax (buoyantSimpleFoam with the gas at rest, fvDOM, black walls)", tracks: [C, S], type: OpenFOAM case}
  - {file: L3P05_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun fluid module with flow no, radiation fvModel, fvDOM)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L3P05_reference_data.zip, label: "Exact values, run results for every ray count and mesh, the exact-solution script", tracks: [all], type: CSV / Python}
check:
  - {key: Q_top, label: "Heat absorbed by the top wall per metre of depth (W/m)"}
  - {key: q_top_mid, label: "Radiative flux absorbed at the middle of the top wall (W/m²)"}
related: [L3-P02]
---

<div class="q-grid">
<div>

**Problem.** A long duct with a square cross-section has its bottom wall heated to 1000 K. The other three walls are held at 300 K. The duct is evacuated, or filled with a gas that neither absorbs nor emits, so heat crosses it only by radiation between the walls. All walls are black. How much heat reaches the top wall, and how is it spread along that wall?

With black walls the answer follows from view factors alone, so it is exact. That makes this the right place to see how a CFD radiation model's own discretisation errors behave.

## Given data

| Item | Value | Unit |
|---|---|---|
| Cross-section | square, 1 × 1 (2D: the duct is infinitely long) | m |
| Bottom wall | 1000 | K |
| Top and side walls | 300 | K |
| Wall emissivity | 1 (black) | – |
| Medium | transparent (absorption coefficient 0) | – |
| Stefan–Boltzmann constant σ | 5.670374419 × 10⁻⁸ | W/(m² K⁴) |

## Deliverables

1. The heat lost by the hot wall and the heat absorbed by the top wall and by each side wall, per metre of depth.
2. The flux absorbed along the top wall, and its value at the middle.
3. How these depend on the number of rays (angular discretisation) and on the mesh.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Radiation fields** (F38). Contours of incident radiation in the enclosure.
2. **PP2 · Heat per wall** (F38, F13). Report the radiation heat transfer rate on each wall per metre of depth.
3. **PP3 · Flux along the top wall** (F02). Plot the absorbed flux along the top wall and read its value at the middle.
4. **PP4 · Ray-count study on one plot** (F04). Write the top-wall flux to a file for each angular discretisation and plot them together.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Wall temperature check** (F09). Report the facet minimum and maximum temperature on each wall.

</div>
<div class="q-aside">

![Schematic of the Radiation in a square enclosure problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l3p05-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L3-P05-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Heat to the top wall:** within 1 %.
- **Flux at the middle of the top wall:** within 2 %.

Why: wall totals are easy for any radiation model; the local flux shows the ray effect unless the angular discretisation is fine enough. See the Answer key.

</div>

<p class="muted" style="font-size:13px">Gas temperature does not matter here: a transparent medium does not take part. In a real furnace the gas absorbs and emits, and the exact solution no longer applies.</p>

</div>
</div>
