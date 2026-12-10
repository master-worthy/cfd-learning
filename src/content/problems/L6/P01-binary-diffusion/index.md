---
type: problem
id: L6-P01
title: Binary diffusion in a channel
level: 6
domain: [fluid, species]
physics: [species transport, diffusion, steady, laminar]
competencies: [C4, C5]
topics: [binary diffusion coefficient, mass fraction, Péclet number, Schmidt number, mixing length, Fourier series solution, axial diffusion, zero-flux wall]
time: 2 h
difficulty: 1
tracks: [C, S]
source: {name: "Exact Fourier-series solution of the plug-flow diffusion problem, derived on the Solution tab and computed by tools/l6p01_exact.py"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page (script included)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "scalarTransportFoam on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "scalarTransport function object case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: fields equal to ESI to 1e-11."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L6P01_fluent_meshes.zip, label: "Channel mesh 50 × 1 m, 1000×40 cells; zones inlet, outlet, top, bottom", tracks: [C, S], type: Fluent .msh}
  - {file: L6P01_openfoam_ESI.zip, label: "Mixing case, openfoam.com syntax (uniform velocity, scalarTransportFoam, split inlet by setExprBoundaryFields)", tracks: [C, S], type: OpenFOAM case}
  - {file: L6P01_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun -solver functions with scalarTransport; squarePulse inlet)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L6P01_reference_data.zip, label: "Exact values, run results, GCI table, the exact-solution script", tracks: [all], type: CSV / Python}
check:
  - {key: c_wall_x5, label: "Mass fraction of A on the lower wall at x = 5 m"}
  - {key: c_wall_x10, label: "Mass fraction of A on the lower wall at x = 10 m"}
  - {key: l_mix, label: "Mixing length: x where the lower-wall value is within 0.01 of 0.5 (m)"}
related: [L3-P01, L6-P02]
---

<div class="q-grid">
<div>

**Problem.** Two streams enter a long channel side by side at the same speed: the lower half carries species A, the upper half carries none. Nothing stirs them, so they mix only by molecular diffusion across the interface, and the mixing zone spreads slowly as the fluid moves downstream. How far down the channel are the streams mixed?

To isolate diffusion, the velocity is uniform across the channel (plug flow, as if the walls were frictionless). Then the problem has an exact solution.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel height H | 1 | m |
| Channel length | 50 | m |
| Velocity | uniform, U = 1 in +x, everywhere | m/s |
| Binary diffusion coefficient D of A in the carrier | 0.01 | m²/s |
| Péclet number Pe = UH/D | 100 | – |
| Inlet mass fraction of A | 1 for y < 0.5 m, 0 for y > 0.5 m | – |
| Walls (y = 0 and y = H) | impermeable: no flux of A | – |

Treat A as a dilute passive species: it does not change the density or the velocity.

## Deliverables

1. Contours of the mass fraction of A.
2. The mass fraction on the lower wall along the channel, and its values at x = 5 m and 10 m.
3. The mixing length: the distance at which the lower-wall value is within 0.01 of the fully mixed value 0.5.
4. A 3-mesh study for the wall values.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Mass fraction contours** (F54). Contours of the mass fraction of A.
2. **PP2 · Wall values along the channel** (F02, F54). Plot the mass fraction on the lower wall against x and read it at 5 and 10 m.
3. **PP3 · Mixing length from exported data** (F04). Write the wall curve to file and find where it comes within 0.01 of 0.5.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Diffusive flux** (F13). Report the species flux through the inlet and outlet.

</div>
<div class="q-aside">

![Schematic of the Binary diffusion in a channel problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l6p01-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L6-P01-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Wall mass fraction at x = 5 m and 10 m:** within 1 % of the exact values. Why: a 40-cell channel gets within 0.15 %; 1 % still catches a wrong D (a factor 10 from mixing up kinematic viscosity and diffusivity, for example) or numerical diffusion from a first-order scheme on a coarse mesh.
- **Mixing length:** within 2 %. Why: it is read where the curve is flat, so it is sensitive to small errors in the wall value.

</div>

<p class="muted" style="font-size:13px">In a real liquid the Schmidt number Sc = ν/D is often around 1000, so species mix far more slowly than momentum and heat. With plug flow only Pe matters.</p>

</div>
</div>
