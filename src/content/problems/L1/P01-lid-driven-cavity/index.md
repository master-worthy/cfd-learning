---
type: problem
id: L1-P01
title: 2D lid-driven cavity flow, Re = 100 and 1000
level: 1
domain: [fluid]
physics: [laminar, steady, incompressible]
competencies: [C1, C3, C4, C6, C8, C9, C10, C11]
topics: [moving wall, closed-domain pressure, mesh study, GCI, benchmark]
time: 3-5 h
difficulty: 1
tracks: [A, B, C, S]
source: {name: "U. Ghia, K. N. Ghia, C. T. Shin (1982), J. Comput. Phys. 48:387–411, Tables I and II", doi: "10.1016/0021-9991(82)90058-4"}
badges: {answer: amber, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Re = 1000: Ghia Tables I–II and the Botella & Peyret values cross-checked against the NaSt3DGP validation table (2026-12-09). Re = 100: Ghia Tables I–II and the Table III vortex values are as transcribed in the pilot, still to re-check against the paper."
  fluent_paths: "Rows linked to the Fluent 2025 R2 help where confirmed; rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "Cases run unchanged with OpenFOAM ESI v2412 (cloud, 2026-12-09): all six meshes converge and reproduce the answer key. Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Run with Foundation OpenFOAM v14 on the owner's laptop (2026-12-09), all six meshes: same iteration counts as ESI and centreline velocities equal to ESI to 1e-10."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: P01_geometry.zip, label: "1 m × 1 m surface on the XY plane, z = 0 (STEP and IGES)", tracks: [A, B], type: STEP/IGES}
  - {file: P01_fluent_meshes.zip, label: "2D Fluent meshes, uniform 32², 64², 128², 256²; zones fluid, lid, walls, interior-fluid", tracks: [C, S], type: Fluent .msh}
  - {file: P01_openfoam_ESI.zip, label: "Ready cases for Re = 100 and 1000, openfoam.com syntax, with Allrun", tracks: [C, S], type: OpenFOAM case}
  - {file: P01_openfoam_Foundation.zip, label: "The same cases in openfoam.org syntax (foamRun)", tracks: [C, S], type: OpenFOAM case, note: "run on v14"}
  - {file: P01_reference_data.zip, label: "Ghia tables as CSV and as Fluent XY files (for Load File), run results, GCI script", tracks: [all], type: CSV / XY / Python}
check:
  - {key: Re100_psi_min, label: "Re = 100: ψmin on your 128² mesh"}
  - {key: Re1000_psi_min, label: "Re = 1000: ψmin on your 128² mesh"}
  - {key: Re1000_u_min, label: "Re = 1000: umin/U on x = 0.5 L"}
  - {key: Re1000_vortex_x, label: "Re = 1000: vortex centre x/L"}
  - {key: Re1000_vortex_y, label: "Re = 1000: vortex centre y/L"}
related: [methods/gci, methods/convergence, methods/case-sheet]
---

<div class="q-grid">
<div>

**Problem.** A square cavity of side *L* is completely filled with an incompressible Newtonian fluid. The top wall (the *lid*) slides to the right at constant speed *U*. The other three walls are fixed. Gravity is neglected. The flow is two-dimensional, laminar and steady.

Compute the steady flow at **Re = UL/ν = 100** and **Re = 1000** and report the quantities listed below.

## Given data

| Item | Value | Unit |
|---|---|---|
| Cavity side L | 1 (square, on the XY plane, origin at the bottom-left corner) | m |
| Lid velocity U | 1, in +x, at y = L | m/s |
| Density ρ | 1 | kg/m³ |
| Dynamic viscosity μ | Re = 100: 0.01 · Re = 1000: 0.001 | kg/(m·s) |
| Kinematic viscosity ν = μ/ρ | 0.01 and 0.001 | m²/s |
| Walls | No slip on all four walls (the lid moves tangentially) | – |
| Pressure | Closed domain: only pressure differences matter | – |

## Deliverables

1. $u/U$ along the vertical centreline x = 0.5 L, and v/U along the horizontal centreline y = 0.5 L, at the 17 stations of Ghia et al. Plot them against the reference.
2. Minimum stream function $\psi_{min}$ (relative to ψ = 0 on the walls) and the location (x, y) of the primary vortex centre.
3. $u_{min}$ on x = 0.5 L, and $v_{max}$ and $v_{min}$ on y = 0.5 L.
4. A 3-mesh study (uniform N × N with N = 64, 128 and 256): observed order p, Richardson-extrapolated value and GCI for $\psi_{min}$ at both Re.
5. Streamline plots for both Re showing the secondary corner vortices.

## Post-processing exercises

Do these once your run has converged. Each one practises a post-processing skill; the codes in brackets point to the [post-processing map](../../methods/post-processing/), which shows where else the skill comes up. How to do each one, and what you should see, is at the end of the Solution tab.

1. **PP1 · Centreline plots against Ghia** (F01–F03). Make the two report lines, plot u on x = 0.5 L and v on y = 0.5 L, and overlay Ghia's points from the reference files. Do it for both Re.
2. **PP2 · Numbers, not just pictures** (F04, F11). Export u along x = 0.5 L from your 128² run to a text file, open it in a spreadsheet or Python, and work out the largest difference from Ghia at the 17 stations.
3. **PP3 · Mesh study on one plot** (F04). Show the u profiles from 64², 128² and 256² on one XY plot, zoomed in around $u_{min}$.
4. **PP4 · Pressure contours that show something** (F05). Display filled contours of static pressure with the automatic range, then fix the range so that the inside of the cavity is readable. Explain why the automatic range fails.
5. **PP5 · Streamlines and corner eddies** (F06, F09). Draw line contours of the stream function. Then choose a second set of levels that makes the corner eddies at Re = 1000 visible. Read $\psi_{min}$ and the wall value of ψ from surface reports.
6. **PP6 · Vectors** (F07). Display velocity vectors coloured by velocity magnitude, then thin them and zoom into the bottom-right corner to see the reversed flow.
7. **PP7 · Monitor what you report** (F08). Write the $u_{min}$ report to a file during the run, then plot that file after the run to show that it is flat.
8. **PP8 · Figures for a report** (F10). Save the streamline plots for both Re as PNG images, at least 1600 pixels wide, with a white background.

**Extra practice (optional).** These go beyond what this problem needs, but they practise skills that later problems use.

- **E1 · Probe** (F17). Click on points near the vortex core and read the velocity magnitude. Find the point where it is smallest and compare with the vortex centre from PP5.
- **E2 · Vorticity in the core** (F05). Contours of vorticity magnitude at Re = 1000. What do you notice about the core of the primary vortex?
- **E3 · Histogram** (F57). A histogram of velocity magnitude over the whole cavity. Which speed range holds most of the cells, and why?

</div>
<div class="q-aside">

![Square cavity of side 1 m. The lid moves at 1 m/s in +x along the top; the other three walls are stationary no-slip walls. Dashed report lines at x = 0.5 L and y = 0.5 L.](./fig/p01-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. P01-1. Geometry, boundary conditions and the two report lines (drawn by tools/plot_p01.py from the given dimensions).</p>

<div class="passbox">

### Pass criteria

- **Centreline velocities vs Ghia:** max |Δ| ≤ 0.010 (Re = 100) and ≤ 0.020 (Re = 1000) on your 128² mesh. Why: Ghia's table is itself a 129² solution, off by up to 0.016 at Re = 1000.
- **$\psi_{min}$ on 128²:** within 0.5% of the extrapolated value in the answer key. Why: about twice the 128² discretisation error of a second-order scheme.
- **Vortex centre:** within ±0.01 L. Why: about one cell on 128².

</div>
</div>
</div>
