---
type: problem
id: L9-P01
title: Converging–diverging nozzle (choking and a normal shock)
level: 9
domain: [fluid]
physics: [compressible, inviscid, steady, shocks]
competencies: [C4, C7, C8]
topics: [converging-diverging nozzle, de Laval nozzle, choked flow, critical mass flow, isentropic flow, area-Mach relation, normal shock, back pressure, total pressure inlet, density-based solver, quasi-one-dimensional flow]
time: 2-3 h
difficulty: 3
tracks: [C, S]
source: {name: "Exact quasi-one-dimensional isentropic flow with a normal shock (area–Mach relation and Rankine–Hugoniot jump), computed by tools/l9p01_exact.py; the relations are in NACA Report 1135 (Ames Research Staff, 1953)", url: "https://ntrs.nasa.gov/citations/19930091059"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact quasi-1D solution computed on the site (script included). The 2D nozzle differs from quasi-1D by a fraction of a percent; the bands allow for it."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "rhoCentralFoam, two cases on three meshes, OpenFOAM ESI v2412 (cloud, 2026-12-11). v2606 run pending."
  foundation: "foamRun -solver shockFluid, the same six runs, Foundation OpenFOAM v13 (cloud, 2026-12-11)."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L9P01_fluent_meshes.zip, label: "Half nozzle (symmetry at y = 0), 100×10 and 200×20 quads; zones inlet, outlet, wall, axis", tracks: [C, S], type: Fluent .msh}
  - {file: L9P01_openfoam_ESI.zip, label: "Both cases, openfoam.com syntax (rhoCentralFoam, totalPressure / totalTemperature inlet)", tracks: [C, S], type: OpenFOAM case}
  - {file: L9P01_openfoam_Foundation.zip, label: "The same cases in openfoam.org syntax (foamRun -solver shockFluid)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L9P01_reference_data.zip, label: "Exact values and profiles, run summaries and centreline data, the exact-solution script", tracks: [all], type: CSV / Python}
check:
  - {key: mdot_param, label: "Mass-flow parameter ṁ √(R T0) / (p0 A*) of case A (–)"}
  - {key: Me_A, label: "Case A exit Mach number, averaged over the exit (–)"}
  - {key: x_shock, label: "Case B shock position on the centreline (m)"}
related: [L4-P02, L4-P03, methods/gci]
---

<div class="q-grid">
<div>

**Problem.** Gas from a large reservoir flows through a planar converging–diverging (de Laval) nozzle. Once the flow is fast enough, the throat chokes: the mass flow stops depending on the back pressure, and the flow downstream of the throat can be supersonic. If the back pressure is too high for a fully supersonic exit, a normal shock stands in the diverging part, and its position is set by the back pressure.

Compute the flow for two back pressures and compare it with quasi-one-dimensional theory.

## Given data

| Item | Value | Unit |
|---|---|---|
| Nozzle half-height | h(x) = 0.1 (1 + 2 (x − 0.5)²), 0 ≤ x ≤ 1 | m |
| Throat | x = 0.5, full height 0.2 (A/A* = 1.5 at inlet and exit) | m |
| Gas | ideal, γ = 1.4, inviscid | – |
| Inlet | reservoir (total) state p0, T0 | – |
| Case A outlet | low back pressure: fully supersonic exit | – |
| Case B outlet | back pressure p_b = 0.826067 p0 | – |

Any consistent units work: everything graded is dimensionless. The OpenFOAM cases use p0 = 1 Pa, T0 = 1 K and R = 1 J/(kg K). In Fluent use air with p0 = 100 000 Pa, T0 = 300 K, R = 287.04 J/(kg K) and cp = 1004.64 J/(kg K) (so γ = 1.4 exactly), and operating pressure 0.

## Deliverables

1. Mach number and p/p0 along the centreline for both cases, on top of the exact quasi-1D solution.
2. The mass-flow parameter ṁ √(R T0) / (p0 A*) for case A, with A* the full throat height per unit depth.
3. The exit Mach number of case A (averaged over the exit) and of case B.
4. The shock position on the centreline in case B (where p/p0 crosses halfway between the exact values just ahead of and just behind the shock).
5. A mesh study on at least three meshes.

## Post-processing exercises

1. **PP1 · Mach contours** (F20). Contours of Mach number for both cases. Mark the sonic line.
2. **PP2 · Centreline plots against theory** (F03, F45). Deliverable 1, with the exact profiles from the reference data.
3. **PP3 · Mass-flow balance** (F12). Net mass flow through inlet and outlet: it must be zero to a fraction of a percent at a steady state.
4. **PP4 · Numerical schlieren** (F44). Density-gradient magnitude in case B to show the shock and how many cells it spans.

</div>
<div class="q-aside">

![Coarse 100 × 10 half-nozzle mesh: the top edge is the nozzle wall, the bottom edge the symmetry line.](./fig/l9p01-mesh.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L9-P01-1. The 100 × 10 half-nozzle mesh (drawn by tools/plot_l9p01.py from the Given data). Inlet on the left, outlet on the right, symmetry along y = 0.</p>

<div class="passbox">

### Pass criteria

- **Mass-flow parameter:** within 0.5 % of the exact value. Why: once the throat chokes, the mass flow depends only on the reservoir state and the throat area. A larger error means the throat is not choked, the inlet is set as a static instead of a total condition, or γ is wrong.
- **Case A exit Mach number:** within 1.5 %. Why: the real 2D flow at a diverging exit is not uniform over the section, so it differs from quasi-1D theory by up to about 1 %.
- **Case B shock position:** within 0.02 m of x = 0.75. Why: the shock position is very sensitive to the back pressure and to total-pressure loss; 0.02 m is two cells of the coarse mesh.

</div>

<p class="muted" style="font-size:13px">Case B: set the back pressure at the outlet only. The flow must find the shock position by itself.</p>

</div>
</div>
