---
type: problem
id: L6-P03
title: Jet mixing (laminar plane jet, two Schmidt numbers)
level: 6
domain: [fluid, species]
physics: [species transport, free jet, steady, laminar, entrainment]
competencies: [C4, C5, C6]
topics: [free jet, Bickley jet, similarity solution, entrainment, Schmidt number, passive scalar, virtual origin, momentum flux, half-width, open boundary, total pressure]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact similarity solution of the laminar plane jet (Bickley) with passive scalars, derived on the Solution tab and computed by tools/l6p03_exact.py. Chosen instead of a turbulent coaxial jet with correlations so the answer is exact"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page (script included). Redefined from the plan's turbulent coaxial jet (correlations, source never confirmed); reversible, see DECISIONS.md."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "simpleFoam with two scalarTransport function objects, 3 meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Run on v2606 pending."
  foundation: "Steady incompressibleFluid case with two scalarTransport function objects run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: identical to ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L6P03_fluent_meshes.zip, label: "Half jet 60 × 20 (x from 10 to 70), 120×40 and 240×80 cells graded towards the axis; zones inlet, outlet, top, axis", tracks: [C, S], type: Fluent .msh}
  - {file: L6P03_openfoam_ESI.zip, label: "Plane-jet case, openfoam.com syntax (simpleFoam, two scalarTransport function objects, exact inlet profiles written by setInlet.py)", tracks: [C, S], type: OpenFOAM case}
  - {file: L6P03_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleFluid + scalarTransport function objects)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L6P03_reference_data.zip, label: "Exact values, run results, GCI table, inlet-profile table, the exact-solution and GCI scripts", tracks: [all], type: CSV / Python}
check:
  - {key: u_c60, label: "Centreline velocity at x = 60 (m/s)"}
  - {key: c2_c60, label: "Centreline value of the Sc = 2 scalar at x = 60 (–)"}
related: [L6-P01, L6-P02]
---

<div class="q-grid">
<div>

**Problem.** A thin slot blows a steady laminar jet into still fluid. The jet carries two tracers that diffuse at different rates. As it travels, the jet entrains the surrounding fluid, slows down and spreads, and the tracers spread with it. Far from the slot, every profile collapses onto one shape, and the decay of the centreline values follows a power law.

To test the CFD against the exact solution and not against the slot's near field, start the computation part-way along the jet: the inlet profiles below are the exact ones at a distance x = 10 from the jet's virtual origin.

## Given data

| Item | Value | Unit |
|---|---|---|
| Fluid | kinematic viscosity ν = 0.01 | m²/s |
| Jet momentum flux per unit depth, K = ∫u² dy over the whole jet | 1 | m³/s² |
| Scalar flux per unit depth, Q = ∫u c dy, each tracer | 1 | m²/s |
| Schmidt numbers of the two tracers | 1 and 2 (diffusivities 0.01 and 0.005) | – |
| Domain (half jet, symmetry on the axis) | x from 10 to 70, y from 0 to 20 | m |
| Inlet profiles at x = 10 | the exact ones below | – |
| Top and outlet | open to still surroundings (pressure 0) | – |

Inlet profiles, with B = (K/(48ν²))<sup>1/3</sup> and η = B y / $x^{2/3}$ at x = 10:

- u = (3K²/(32νx))<sup>1/3</sup> sech²η
- v = (A/3) $x^{-2/3}$ [2η sech²η − tanh η], with A = (3K²/(32ν))<sup>1/3</sup> / B
- c = Q / (A I) · $x^{-1/3}$ sech<sup>2Sc</sup>η, with I = 4/3 for Sc = 1 and 16/15 for Sc = 2

`setInlet.py` in the OpenFOAM download and a CSV table in the reference data give these values face by face.

## Deliverables

1. The centreline velocity and both centreline tracer values along the jet, and their values at x = 60.
2. The velocity and tracer half-widths at x = 60.
3. The profiles at x = 60 in the similarity variable η, compared with the exact shapes.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Centreline decay** (F56, F02). Plot centreline velocity and both tracers against x.
2. **PP2 · Half-widths from profiles** (F56, F14). Plot profiles at several x on one plot and read the half-widths at x = 60.
3. **PP3 · Similarity collapse** (F22, F23). Plot the x = 60 profile against the similarity variable η and compare with the exact shapes.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Tracer contours side by side** (F05). Show both tracers with the same colour range.

</div>
<div class="q-aside">

![Schematic of the Jet mixing (laminar plane jet, two Schmidt numbers) problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l6p03-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L6-P03-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Centreline velocity at x = 60:** within 1 %.
- **Centreline Sc = 2 tracer at x = 60:** within 1 %.

Why: both follow exactly from the similarity solution. See the Answer key.

</div>

<p class="muted" style="font-size:13px">The similarity solution is exact for the boundary-layer form of the equations; the full equations differ by terms of order (half-width / x)², below 0.2 % here.</p>

</div>
</div>
