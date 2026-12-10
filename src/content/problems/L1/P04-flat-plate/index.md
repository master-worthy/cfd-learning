---
type: problem
id: L1-P04
title: Laminar flat plate, Blasius boundary layer
level: 1
domain: [fluid]
physics: [laminar, steady, incompressible, boundary layer]
competencies: [C1, C3, C4, C6, C8, C9, C10]
topics: [boundary layer, similarity solution, skin friction, displacement thickness, graded mesh, far-field boundaries]
time: 3-4 h
difficulty: 2
tracks: [C, S]
source: {name: "N. Hatta, J. Kokado, S. Yabushita (1985), On the accurate numerical solution of Blasius equation for laminar boundary layer along a flat plate, Memoirs of the Faculty of Engineering, Kyoto University 47(1):18–25, Table 1", url: "https://repository.kulib.kyoto-u.ac.jp/dspace/bitstream/2433/281285/1/mfeku_47_1_18.pdf"}
badges: {answer: amber, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Blasius constants and profile values from Hatta et al. (1985), Table 1, opened 2026-12-09 through a text extraction of the open-access PDF. To re-check digit by digit against the printed table."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "Case run with OpenFOAM ESI v2412 (cloud, 2026-12-09) on three meshes; Cf, δ* and θ within 0.6 % of Blasius. Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Run with Foundation OpenFOAM v14 on the owner's laptop (2026-12-09), three meshes: velocity profiles equal to ESI to 1e-9, same iteration counts."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: P04_fluent_meshes.zip, label: "2D Fluent meshes, graded: run-in + plate, 100×50 and 200×100 cells; zones inlet, outlet, top, runin, plate", tracks: [C, S], type: Fluent .msh}
  - {file: P04_openfoam_ESI.zip, label: "Flat-plate case, openfoam.com syntax, with Allrun", tracks: [C, S], type: OpenFOAM case}
  - {file: P04_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun)", tracks: [C, S], type: OpenFOAM case, note: "run on v14"}
  - {file: P04_reference_data.zip, label: "Blasius table as CSV and as Fluent XY files at x = 0.5 and 0.8 m, run results, GCI script", tracks: [all], type: CSV / XY / Python}
check:
  - {key: cf_x05, label: "Cf·√Re_x at x = 0.5 m"}
  - {key: cf_x08, label: "Cf·√Re_x at x = 0.8 m"}
  - {key: dstar_x08, label: "Displacement thickness δ* at x = 0.8 m", unit: "m"}
related: [L1-P02, methods/gci, methods/convergence]
---

<div class="q-grid">
<div>

**Problem.** A uniform stream of speed *U* flows along a thin flat plate aligned with it. Viscosity slows the fluid next to the plate and a thin *boundary layer* grows from the leading edge. Compute the laminar flow over the first metre of the plate and compare the boundary layer with the classical similarity solution of Blasius.

This is the first problem where the domain has to be *invented*: the real plate sits in an unbounded stream, and you must decide where to put the inlet, the top and the outlet, and what to impose there.

## Given data

| Item | Value | Unit |
|---|---|---|
| Free-stream speed U | 1, in +x | m/s |
| Density ρ | 1 | kg/m³ |
| Dynamic viscosity μ | 1×10⁻⁴ | kg/(m·s) |
| Plate | leading edge at x = 0, length L = 1, zero thickness | m |
| Reynolds number at the trailing edge $\mathrm{Re}_L = \rho U L/\mu$ | 10 000 | – |
| Suggested domain | inlet at x = −0.25 m (symmetry from there to the leading edge), top at y = 0.3 m, outlet at x = 1 m | m |

## Deliverables

1. Velocity profiles $u/U$ at x = 0.25, 0.5 and 0.8 m, plotted against $\eta = y\sqrt{U/(\nu x)}$ together with the Blasius profile.
2. The skin-friction coefficient $C_f = \tau_w/(\tfrac{1}{2}\rho U^2)$ along the plate, plotted as $C_f\sqrt{Re_x}$ against $\mathrm{Re}_x = Ux/\nu$.
3. At x = 0.8 m: displacement thickness $\delta^*$ and momentum thickness θ.
4. A 3-mesh study (each direction refined by 2) for $C_f\sqrt{Re_x}$ at x = 0.5 and 0.8 m and for $\delta^*$ at x = 0.8 m.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, and what you should see, is at the end of the Solution tab.

1. **PP1 · Zoom and save a view** (F26, F12). Zoom into the leading edge, show the mesh there, and save the view so you can come back to it. Then count the cells across the boundary layer at x = 0.8 m.
2. **PP2 · Find the edge of the boundary layer with contours** (F05). Show contours of x-velocity limited to the band between 0.99 and 1.00 m/s. The lower edge of the band is the 99 % thickness. How thick is it at x = 0.8 m?
3. **PP3 · Similarity collapse** (F22, F23). Plot u/U at x = 0.25, 0.5 and 0.8 m against $\eta = y\sqrt{U/(\nu x)}$ instead of y (deliverable 1). Do the three profiles fall on one curve?
4. **PP4 · Skin friction in Blasius form** (F22, F24). Plot $C_f\sqrt{Re_x}$ along the plate against $\mathrm{Re}_x$ (deliverable 2).
5. **PP5 · Thicknesses by line integrals** (F25). Get $\delta^*$ and θ at x = 0.8 m straight from Fluent with surface integrals, no spreadsheet (deliverable 3).
6. **PP6 · Export for your own plots** (F11). Export the wall shear stress and skin-friction coefficient on the plate to a text file and plot $C_f\sqrt{Re_x}$ yourself in Python or a spreadsheet.

**Extra practice (optional).** Not needed here, but these practise skills used later.

- **E1 · Pathlines over the plate** (F34). Release pathlines from a line upstream of the plate. Do they stay horizontal over the plate?
- **E2 · The vertical velocity** (F05). Contours of y-velocity. Why is it positive above the plate when nothing blows upward?
- **E3 · Vectors at the leading edge** (F07). Vectors in your saved leading-edge view. How many cells does it take for the layer to form?

</div>
<div class="q-aside">

![Schematic of the Laminar flat plate, Blasius boundary layer problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/p04-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L1-P04-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **$C_f\sqrt{Re_x}$ at x = 0.5 and 0.8 m:** within 2 % of the Blasius value. Why: Blasius is the thin-layer limit; at $\mathrm{Re}_{x}$ of a few thousand the full equations differ from it by roughly $1/\sqrt{Re_x}$, about 1 %, before any mesh error.
- **$\delta^*$ and θ at x = 0.8 m:** within 2 %, for the same reason.
- **Profiles:** max |$u/U$ − Blasius| ≤ 0.02 at x = 0.8 m.
- **Mesh study:** GCI on the fine mesh below 1 % for the $C_f$ values.

</div>

<p class="muted" style="font-size:13px">Hint: the boundary layer at x = 0.8 m is only about 4.4 cm thick. Count how many cells you have across it before you run.</p>

</div>
</div>
