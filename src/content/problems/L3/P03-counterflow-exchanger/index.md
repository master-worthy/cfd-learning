---
type: problem
id: L3-P03
title: Counterflow heat exchanger (conjugate heat transfer)
level: 3
domain: [thermal, fluid]
physics: [conjugate heat transfer, steady, laminar, plug flow, multi-region]
competencies: [C4, C5, C6]
topics: [conjugate heat transfer, overall heat transfer coefficient, thermal resistance, effectiveness, NTU, counterflow, solid zone, coupled wall, entrance effect, multi-region mesh]
time: 3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact fully developed relations (thermal resistances in series), derived on the Solution tab and computed by tools/l3p03_exact.py. The epsilon-NTU formula is used only as a comparison, not as the answer"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page (script included). Redefined from the plan's concentric-tube version so the answer is exact; reversible, see DECISIONS.md."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "chtMultiRegionSimpleFoam, 4 meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Run on v2606 pending."
  foundation: "foamMultiRun case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: same U, θ and ε as ESI to all printed digits."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L3P03_fluent_meshes.zip, label: "Exchanger 1 m × 22 mm, 2 400 and 9 600 cells; cell zones fluidA, solid, fluidB; coupled walls fluidA_to_solid and solid_to_fluidB", tracks: [C, S], type: Fluent .msh}
  - {file: L3P03_openfoam_ESI.zip, label: "Exchanger case, openfoam.com syntax (chtMultiRegionSimpleFoam, three regions, frozen plug flow)", tracks: [C, S], type: OpenFOAM case}
  - {file: L3P03_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamMultiRun: fluid, solid, fluid; plug flow with flow no)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L3P03_reference_data.zip, label: "Exact values, run results for every mesh, GCI table, the exact-solution and GCI scripts", tracks: [all], type: CSV / Python}
check:
  - {key: U_mid, label: "Overall heat transfer coefficient U in the middle of the exchanger (W/(m² K))"}
  - {key: theta_mid, label: "Wall-surface temperature ratio θ on the hot side, middle of the exchanger (–)"}
related: [L3-P01, L1-P03]
---

<div class="q-grid">
<div>

**Problem.** Hot water flows through a flat channel. Cold water flows the other way through an identical channel beside it, separated by a thin steel wall. The outer walls are insulated. How well does heat cross from one stream to the other, and how much of the possible temperature change does each stream get?

To keep the answer exact, the water moves as plug flow: the same speed everywhere across each channel (think of slip walls). The heat still has to conduct across the water to reach the wall, and that is where most of the resistance lies.

## Given data

| Item | Value | Unit |
|---|---|---|
| Length L | 1 | m |
| Channel height H (each) | 10 | mm |
| Wall thickness t | 2 | mm |
| Wall conductivity $k_{w}$ (steel) | 15 | W/(m K) |
| Water: ρ, $c_{p}$, k | 1000, 4000, 0.6 | kg/m³, J/(kg K), W/(m K) |
| Velocity (plug flow), both streams | 1 | mm/s |
| Hot inlet (stream A, at x = 0) | 350 | K |
| Cold inlet (stream B, at x = L) | 300 | K |
| Outer walls | adiabatic | – |

Treat it as 2D (per metre of depth).

## Deliverables

1. The overall heat transfer coefficient U in the middle of the exchanger, from the computed wall heat flux and the two bulk temperatures.
2. The temperature of the wall surface on the hot side, as the ratio θ = ($T_{wall,A}$ − $T_{b,B}$) / ($T_{b,A}$ − $T_{b,B}$), at the same place.
3. The outlet temperatures and the effectiveness ε. Compare with the ε-NTU formula and explain the difference.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Zones and interfaces** (F12, F37). Display the mesh by zone, with the two fluids and the solid wall in different colours, and find the coupled interface walls.
2. **PP2 · Temperature through the wall** (F37). Plot temperature along a line crossing fluid A, the solid and fluid B at mid-length.
3. **PP3 · Heat through the wall and bulk temperatures** (F33, F35). Report the heat transfer rate through each interface wall and the mass-weighted temperatures at mid-length in each stream.
4. **PP4 · Outlet temperatures and effectiveness** (F13). Report the mass-weighted outlet temperature of each stream and compute ε.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Contours in the solid only** (F05). Show temperature contours in the solid zone alone with its own colour range.
- **E2 · Pathlines in both streams** (F34). Release pathlines from both inlets.

</div>
<div class="q-aside">

![Schematic of the Counterflow heat exchanger (conjugate heat transfer) problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l3p03-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L3-P03-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **U in the middle:** within 1 %.
- **θ in the middle:** within 1 %.

Why: both have exact values in the fully developed middle part of the exchanger. The effectiveness is not graded; see the Answer key.

</div>

<p class="muted" style="font-size:13px">Bulk temperature: with plug flow it is simply the average temperature across the channel.</p>

</div>
</div>
