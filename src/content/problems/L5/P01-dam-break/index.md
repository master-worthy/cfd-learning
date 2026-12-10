---
type: problem
id: L5-P01
title: Dam break (collapse of a water column)
level: 5
domain: [fluid, multiphase]
physics: [two-phase flow, VOF, free surface, transient]
competencies: [C4, C5, C6, C7, C8]
topics: [volume of fluid, free surface, dam break, surge front, gravity current, experimental validation, time origin, scale effects]
time: 3-4 h
difficulty: 2
tracks: [C, S]
source: {name: "Martin, J. C., Moyce, W. J. (1952). Part IV. An experimental study of the collapse of liquid columns on a rigid horizontal plane. Phil. Trans. R. Soc. Lond. A 244:312-324, table 1", url: "https://doi.org/10.1098/rsta.1952.0006"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Front positions read from the printed table 1 (mean columns) of the opened paper."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "interFoam on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Run on v2606 pending."
  foundation: "incompressibleVoF case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: front arrival times within 0.003 of ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L5P01_fluent_meshes.zip, label: "Tank 6a × 2a (a = 57.15 mm), 120×40 and 240×80 cells; zones floor, walls, atmosphere", tracks: [C, S], type: Fluent .msh}
  - {file: L5P01_openfoam_ESI.zip, label: "Dam-break case, openfoam.com syntax (interFoam, setFields column)", tracks: [C, S], type: OpenFOAM case}
  - {file: L5P01_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun -solver incompressibleVoF)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L5P01_reference_data.zip, label: "Experimental front positions (table 1 means), run results, front histories, the post-processing script", tracks: [all], type: CSV / Python}
check:
  - {key: T_Z3, label: "T = t √(g/a) when the front reaches Z = 3, times aligned as in the experiment"}
  - {key: T_Z4, label: "T when the front reaches Z = 4, times aligned as in the experiment"}
related: [L5-P02]
---

<div class="q-grid">
<div>

**Problem.** A square column of water stands in the corner of a tank, held by a thin diaphragm. The diaphragm is removed at t = 0. The water collapses and a surge runs along the floor. Martin and Moyce filmed this in 1952 and tabulated the front position against time. Reproduce their measurements with a free-surface (VOF) model.

## Given data

| Item | Value | Unit |
|---|---|---|
| Water column | width a = 57.15 (2¼ in), height a, against the left wall | mm |
| Tank | 6a long, 2a high, open at the top (2D) | – |
| Water | ρ = 998.2 kg/m³, ν = 1.0 × 10⁻⁶ m²/s | – |
| Air | ρ = 1 kg/m³, ν = 1.48 × 10⁻⁵ m²/s | – |
| Surface tension | 0.07 | N/m |
| Gravity | 9.81 | m/s² |
| Walls and floor | no slip | – |

Results are compared in the paper's variables: front distance from the left wall Z = z/a, time T = t $\sqrt{g/a}$.

## Deliverables

1. Snapshots of the free surface during the collapse.
2. The front position Z against T, compared with the experiment.
3. T at which the front reaches Z = 3 and Z = 4, with the time origin chosen as in the experiment (see below).
4. A 3-mesh study.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Free surface snapshots** (F49, F45). Show the water volume fraction at several times.
2. **PP2 · Interface as an iso-surface** (F18, F49). Draw only the free surface, as the 0.5 level of the volume fraction.
3. **PP3 · Front position against time** (F50, F40). Track the surge front Z(T) during the run.
4. **PP4 · Animation** (F43). Animate the collapse.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Courant number** (F05). Check the Courant number during the run.
- **E2 · Water volume conservation** (F51). Report the water volume at several times.

</div>
<div class="q-aside">

![Schematic of the Dam break (collapse of a water column) problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l5p01-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L5-P01-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **T at Z = 3 and at Z = 4:** each within 5 % of the experiment (larger column, a = 4½ in).

Why: the repeated runs in the paper scatter by about ±2 % at these points, and the time origin of the experiment is uncertain (see the Answer key).

</div>

<p class="muted" style="font-size:13px">The experiment could not record the instant of release. Its times are shifted so that T = 0.80 when Z = 1.44. Do the same with your results before you compare.</p>

</div>
</div>
