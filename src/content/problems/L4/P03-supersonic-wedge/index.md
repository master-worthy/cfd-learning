---
type: problem
id: L4-P03
title: Supersonic wedge
level: 4
domain: [fluid]
physics: [compressible, inviscid, supersonic, steady, shocks]
competencies: [C7, C8]
topics: [oblique shock, theta-beta-Mach relation, Mach number, shock capturing, supersonic inlet and outlet boundary conditions, pseudo-transient marching, density-based solver]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact oblique-shock relations (θ–β–M relation and normal-shock jump conditions), computed by tools/oblique_shock.py; derivation outline on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact values computed on the site (script included)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "rhoCentralFoam on three meshes (80×60 to 320×240), OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "shockFluid case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: within 0.01 degrees and 1e-4 of ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L4P03_fluent_meshes.zip, label: "Ramp meshes 80×60 and 160×120 cells; zones inlet (far field), outlet, top (symmetry), runin (symmetry), ramp (wall)", tracks: [C, S], type: Fluent .msh}
  - {file: L4P03_openfoam_ESI.zip, label: "Ramp case, openfoam.com syntax (rhoCentralFoam, marched to steady state)", tracks: [C, S], type: OpenFOAM case}
  - {file: L4P03_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun -solver shockFluid)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L4P03_reference_data.zip, label: "Exact oblique-shock values, run results, GCI table, the oblique-shock script", tracks: [all], type: CSV / Python}
check:
  - {key: beta_deg, label: "Shock angle β from the free-stream direction (degrees)"}
  - {key: p2_p1, label: "Pressure on the ramp divided by the free-stream pressure, p₂/p₁"}
  - {key: m2, label: "Mach number behind the shock, M₂"}
related: [L4-P02]
---

<div class="q-grid">
<div>

**Problem.** A uniform supersonic stream meets a ramp (one side of a wedge) that turns it through 10°. The flow cannot sense the ramp ahead of time, so it turns abruptly through a straight oblique shock that starts at the corner. Behind the shock the flow is again uniform, parallel to the ramp, slower and at higher pressure. Compute the flow and compare the shock angle and the post-shock state with the exact oblique-shock relations.

## Given data

| Item | Value | Unit |
|---|---|---|
| Free-stream Mach number M₁ | 2.0 | – |
| Ramp angle θ | 10° | – |
| Gas | ideal, γ = 1.4, inviscid | – |
| Free-stream pressure p₁, temperature T₁ | 1, 1 (with R = 1 J/(kg K), so ρ₁ = 1) | Pa, K |
| Free-stream velocity | M₁ $\sqrt{\gamma RT₁}$ = 2.36643 | m/s |
| Domain | flat run-in −0.5 ≤ x ≤ 0, ramp from (0, 0) to x = 1.5, top at y = 1.5 | m |

The flow is 2D and inviscid. Make the domain tall enough that the shock leaves through the outlet, not the top.

## Deliverables

1. Pressure (or Mach number) contours, with the shock visible.
2. The shock angle β, the pressure ratio p₂/p₁ on the ramp and the Mach number M₂ behind the shock.
3. A 3-mesh study for β and p₂/p₁.
4. A pressure profile across the shock on a horizontal line, showing how many cells the shock is spread over.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Mach and pressure contours** (F44, F05). Contours of Mach number and of static pressure, with the shock clearly visible.
2. **PP2 · Shock angle from a picture and from data** (F02). Measure β from contours, then from where the pressure jumps along two horizontal lines.
3. **PP3 · Numerical schlieren** (F22). A density-gradient picture of the shock.
4. **PP4 · Shock thickness** (F02, F04). Plot pressure on one horizontal line for each mesh and count the cells across the jump.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Ramp pressure from a report** (F09). Report the area-weighted average pressure on the ramp.

</div>
<div class="q-aside">

![Schematic of the Supersonic wedge problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l4p03-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L4-P03-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Shock angle β:** within 0.5° of the exact value. Why: a captured shock is a few cells thick, so its angle can only be located to a fraction of a degree on practical meshes; a wrong Mach number or γ moves it by more than 1°.
- **p₂/p₁ and M₂:** within 1 %. Why: the uniform region behind the shock is fixed by conservation and is accurate even on coarse meshes.
- **Converged steady state:** the mean ramp pressure changes by less than 0.1 % over the last flow-through time.

</div>

<p class="muted" style="font-size:13px">A density-based solver marched in time is the natural choice; a pressure-based solver also works if it handles compressibility.</p>

</div>
</div>
