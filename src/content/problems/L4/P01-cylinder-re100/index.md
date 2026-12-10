---
type: problem
id: L4-P01
title: Cylinder in a channel, Re = 100
level: 4
domain: [fluid]
physics: [transient, laminar, incompressible, vortex shedding]
competencies: [C4, C5, C6, C7]
topics: [vortex shedding, Strouhal number, drag coefficient, lift coefficient, time step, Courant number, monitors, periodic state, DFG benchmark]
time: 4-6 h
difficulty: 3
tracks: [C, S]
source: {name: "FEATFLOW, DFG flow around cylinder benchmark 2D-2 (Re = 100), finest reference row (level 6, k = 1/200)", url: "https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/flow/dfg_benchmark2_re100.html"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Reference values read from the opened FEATFLOW benchmark page (mirror at wwwold.mathematik.tu-dortmund.de)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "pimpleFoam on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-09). Run on v2606 pending."
  foundation: "incompressibleFluid case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes: N1 and N2 as ESI to 3-4 digits; N3 within 1 % (restarted run, difference not yet explained)."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L4P01_fluent_meshes.zip, label: "Meshes N2 (16 800 cells) and N3 (37 800 cells), the same as the OpenFOAM runs; zones inlet, outlet, walls, cylinder", tracks: [C, S], type: Fluent .msh}
  - {file: L4P01_openfoam_ESI.zip, label: "Cylinder case, openfoam.com syntax (12-block mesh with an O-grid, parabolic inlet by setExprBoundaryFields, pimpleFoam, forceCoeffs and probes)", tracks: [C, S], type: OpenFOAM case}
  - {file: L4P01_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleFluid, fixedProfile parabolic inlet)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L4P01_reference_data.zip, label: "Run results, GCI table, Cd and Cl histories of the three runs", tracks: [all], type: CSV}
check:
  - {key: cd_max, label: "Maximum drag coefficient over one shedding cycle"}
  - {key: cl_max, label: "Maximum lift coefficient over one shedding cycle"}
  - {key: st, label: "Strouhal number St = f D / U_mean"}
related: [L1-P01, L4-P02]
---

<div class="q-grid">
<div>

**Problem.** A circular cylinder sits slightly off-centre in a channel. At Re = 100 the wake is unstable: vortices shed alternately from the top and bottom, and the drag and lift on the cylinder oscillate with a fixed period. This is the classic test of a transient solver, and it has accurate published reference values.

Your job is to reach the periodic state, then measure one shedding cycle.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel | 2.2 long, 0.41 high (2D) | m |
| Cylinder | diameter D = 0.1, centre at (0.2, 0.2) | m |
| Inlet (x = 0) | parabolic, u = 4 $U_{m}$ y (0.41 − y) / 0.41², $U_{m}$ = 1.5 | m/s |
| Mean inlet velocity $U_{mean}$ | 2/3 × 1.5 = 1.0 | m/s |
| Outlet (x = 2.2) | pressure outlet | – |
| Channel walls, cylinder | no slip | – |
| Kinematic viscosity ν | 0.001 | m²/s |
| Density ρ | 1 | kg/m³ |
| Reynolds number $U_{mean}$ D / ν | 100 | – |

Coefficients use $U_{mean}$ and D: $C_{D}$ = 2 $F_{D}$ / (ρ $U_{mean}$² D), per unit depth; the same for $C_{L}$.

## Deliverables

1. The lift history from rest until the shedding is periodic.
2. For one cycle (from one lift minimum to the next): maximum, minimum and mean of $C_{D}$ and $C_{L}$.
3. The Strouhal number St = f D / $U_{mean}$.
4. A 3-mesh study with GCI for $C_{D,max}$, $C_{L,max}$ and St.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Force coefficients against time** (F21, F31, F40). Monitor $C_D$ and $C_L$ during the run and save them to a file.
2. **PP2 · Strouhal number by FFT** (F41). Find the shedding frequency from the lift history.
3. **PP3 · Time-averaged and RMS fields** (F42). Average the velocity and pressure over several shedding cycles and plot the mean and RMS fields.
4. **PP4 · Animation of the wake** (F43). Make an animation of vorticity over one shedding cycle.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Probe in the wake** (F17, F40). Monitor the cross-stream velocity at a point 2D behind the cylinder.
- **E2 · Q-criterion** (F22). Show vortex cores with Q.

</div>
<div class="q-aside">

![Schematic of the Cylinder in a channel, Re = 100 problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l4p01-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L4-P01-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **$C_{D,max}$:** within 1 %.
- **$C_{L,max}$:** within 3 %.
- **St:** within 2 %.

Why: a medium mesh (16 800 cells) with a second-order time scheme meets all three; the coarse reference mesh (4 200 cells) fails two (see the Answer key).

</div>

<p class="muted" style="font-size:13px">The cylinder is 0.005 m below the channel centreline (0.205 m), so the set-up is not symmetric and the mean lift over a cycle is not exactly zero (reference: −0.0173).</p>

</div>
</div>
