---
type: problem
id: L3-P01
title: Heated pipe, laminar and turbulent
level: 3
domain: [fluid, thermal]
physics: [laminar, steady, incompressible, heat transfer, axisymmetric]
competencies: [C4, C5, C7]
topics: [Nusselt number, bulk temperature, thermal entry length, Graetz problem, constant wall temperature, constant heat flux, Péclet number, axisymmetric wedge]
time: 3 h (laminar part)
difficulty: 2
tracks: [C, S]
source: {name: "Laminar part: exact fully developed values derived on the Solution tab and by tools/l3p01_graetz.py (constant heat flux 48/11; constant wall temperature from the Graetz eigenvalue problem). Turbulent part (Gnielinski correlation): not yet written"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Laminar values derived here (closed form and a shooting solution of the eigenvalue problem, script included). The turbulent part is not written yet: it waits for an opened source of the correlation."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "Laminar cases (constant wall temperature and constant heat flux, 3 meshes each) run with OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Cases for v13/v14 (flow and T in one foamRun) run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: developed Nu within 0.5 % of the exact values and within 0.1 % of ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L3P01_fluent_meshes.zip, label: "Axisymmetric pipe meshes D = 1 m, L = 40 m: 800×20 and 1600×40 cells; zones inlet / outlet / wall / axis", tracks: [C, S], type: Fluent .msh}
  - {file: L3P01_openfoam_Foundation.zip, label: "The same two cases in openfoam.org syntax (foamRun, incompressibleFluid + scalarTransport)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L3P01_openfoam_ESI.zip, label: "Laminar heated-pipe cases (constant wall temperature, constant heat flux), openfoam.com syntax: 5° wedge, fixed Poiseuille velocity, scalarTransportFoam", tracks: [C, S], type: OpenFOAM case}
  - {file: L3P01_reference_data.zip, label: "Derived fully developed Nu, run results, GCI table, the eigenvalue script and the GCI script", tracks: [all], type: CSV / Python}
check:
  - {key: nu_cwt, label: "Fully developed Nu_D, constant wall temperature"}
  - {key: nu_chf, label: "Fully developed Nu_D, constant wall heat flux"}
related: [L1-P03, L3-P02, methods/gci]
---

<div class="q-grid">
<div>

**Problem.** Fluid flows through a long round pipe in fully developed laminar flow and enters a heated section. Near the start of the heating the thermal boundary layer is thin and the heat transfer coefficient is high; further down the temperature profile stops changing shape and the Nusselt number settles to a constant that depends only on how the wall is heated. Compute that development for the two classic wall conditions and find the constants.

This page has the **laminar part**. The turbulent part (same pipe at Re ≈ 10⁴, compared with a published correlation) will be added later.

## Given data

| Item | Value | Unit |
|---|---|---|
| Pipe diameter D | 1 | m |
| Heated length | 40 D | m |
| Mean velocity Ub | 1 | m/s |
| Velocity at the start of the heated section | fully developed (parabolic) | – |
| Density ρ, specific heat cp | 1, 1 | kg/m³, J/(kg K) |
| Thermal conductivity k (so α = k/(ρcp)) | 0.01 | W/(m K) |
| Péclet number Pe = Ub D/α | 100 | – |
| Inlet temperature | 0 | °C |
| Case A: constant wall temperature | T_w = 1 | °C |
| Case B: constant wall heat flux | q″ = 0.01 (so ∂T/∂r = 1 K/m at the wall) | W/m² |

Choose any viscosity you like that keeps the flow laminar (for example Re = 100 with μ = 0.01, Pr = 1); the fully developed Nusselt numbers do not depend on Re or Pr separately, only the entry length does, through Pe.

## Deliverables

1. The local Nusselt number Nu_D(x) = h(x) D / k along the pipe for both cases, with h based on the **bulk** (mixing-cup) temperature: h = q″_w / (T_w − T_b).
2. The fully developed Nu_D for each case, and the distance at which it is reached.
3. A 3-mesh study for the fully developed values, with the observed order.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Temperature and heat flux on the wall** (F33). Contours of static temperature over the pipe (mirrored about the axis), then plot the wall heat flux and the wall temperature along x.
2. **PP2 · Bulk temperature by mass-weighted average** (F18, F35). Cut iso-surfaces at several x and report the mass-weighted (mixing-cup) average temperature on each. Why not the area-weighted average?
3. **PP3 · Local Nusselt number as a custom field function** (F22, F35). Build Nu(x) = q″w D / (k (Tw − Tb(x))) and plot it along the wall.
4. **PP4 · Energy balance** (F13, F33). Check that the heat entering through the wall equals the enthalpy rise of the fluid between inlet and outlet.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Contours with a fixed colour range** (F05). Show temperature with the same fixed range for the laminar and the turbulent case so that they can be compared side by side.
- **E2 · Heat-flux report during the run** (F08). Add a report definition of the wall heat flux and plot it during the run.

</div>
<div class="q-aside">

![Schematic of the Heated pipe, laminar and turbulent problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l3p01-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L3-P01-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Fully developed Nu_D, constant wall temperature:** within 2 % of the exact value. Why: a first-order wall gradient on a 20-cell radius is about 1 % low; 2 % still catches the common mistakes (centreline or area-averaged temperature instead of the bulk temperature, wrong k), which give 10 % or more.
- **Fully developed Nu_D, constant heat flux:** within 2 %, same reason.
- **Entry length:** reported, not graded.

</div>

<p class="muted" style="font-size:13px">Pe = 100 is chosen so that the flow becomes thermally developed within 40 D. Axial conduction is small at this Pe (it changes the constant-wall-temperature value by 0.01 %); the Solution tab shows how to check.</p>

</div>
</div>
