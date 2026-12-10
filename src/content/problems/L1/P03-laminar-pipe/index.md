---
type: problem
id: L1-P03
title: Laminar pipe, developing flow
level: 1
domain: [fluid]
physics: [laminar, steady, incompressible, axisymmetric]
competencies: [C1, C3, C4, C6, C9, C10, C11]
topics: [axisymmetric, wedge, entrance length, force balance, solver choice, exact solution]
time: 2-4 h
difficulty: 2
tracks: [C, S]
source: {name: "Hagen–Poiseuille exact solution (derived on the Solution tab); entrance-length correlation of Durst et al. (2005), J. Fluids Eng. 127:1154–1160, as quoted in arXiv:1707.04947, Eq. (2a)", url: "https://arxiv.org/abs/1707.04947"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Graded values are exact (Hagen–Poiseuille). The entrance length is shown against the Durst et al. correlation as quoted in a later paper; the original was not opened, so it is not graded."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen (axisymmetric setup)."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "icoFoam case run with OpenFOAM ESI v2412 (cloud, 2026-12-09) on three meshes; matches Hagen–Poiseuille. simpleFoam on the same wedge mesh gives dp/dx 25 % high (documented on the Solution tab). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Steady incompressibleFluid case run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on ny 10, 20 and 40: centreline speed at x = 12 m 1.9756, 1.9930, 1.9978, the same as the ESI icoFoam runs to four digits. The stop criterion is residualControl p 1e-10; the first laptop v14 run with p 1e-7 stopped early on ny 40 (0.16 % low)."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: P03_fluent_meshes.zip, label: "2D axisymmetric Fluent meshes, 15 m × 0.5 m (x = axis): 150×10 and 300×20; zones inlet, outlet, wall, axis", tracks: [C, S], type: Fluent .msh}
  - {file: P03_openfoam_ESI.zip, label: "Wedge cases, openfoam.com syntax: icoFoam (reference) and simpleFoam (the lesson), with Allrun", tracks: [C, S], type: OpenFOAM case}
  - {file: P03_openfoam_Foundation.zip, label: "Wedge case in openfoam.org syntax (foamRun, steady)", tracks: [C, S], type: OpenFOAM case, note: "run on v14"}
  - {file: P03_reference_data.zip, label: "Exact profile as CSV and Fluent XY file, run results, GCI script", tracks: [all], type: CSV / XY / Python}
check:
  - {key: pipe_dpdx, label: "dp/dx in the fully developed region (with its sign)", unit: "Pa/m"}
  - {key: pipe_tau_w, label: "Wall shear stress τw, fully developed", unit: "Pa"}
  - {key: pipe_umax, label: "Centreline speed, fully developed", unit: "m/s"}
related: [L1-P02, methods/gci]
---

<div class="q-grid">
<div>

**Problem.** Fluid enters a long straight pipe of diameter *D* with a uniform velocity Ū. The walls slow the fluid near them, the core speeds up to keep the flow rate, and after some distance the profile stops changing: the flow is fully developed, and the classic Hagen–Poiseuille solution applies. Compute the flow, check it against the exact solution, and measure how long the development takes.

The pipe is round, so the flow is the same at every angle around the axis. Use that: solve it as a 2D axisymmetric problem.

## Given data

| Item | Value | Unit |
|---|---|---|
| Pipe diameter D (radius R) | 1 (0.5) | m |
| Pipe length | 15 D = 15 | m |
| Density ρ | 1 | kg/m³ |
| Dynamic viscosity μ | 0.01 | kg/(m·s) |
| Inlet velocity | uniform Ū = 1, along the axis | m/s |
| Outlet | gauge pressure 0 | Pa |
| Reynolds number $\mathrm{Re} = \rho \bar{U} D/\mu$ | 100 | – |
| Walls | No slip | – |

## Deliverables

1. The velocity profile u(r) at x = 12 m, plotted against your exact solution.
2. In the fully developed region: dp/dx, the wall shear stress $\tau_w$, the centreline speed, and the Darcy friction factor f.
3. A force balance on a fully developed slice of pipe: does the pressure force match the wall friction?
4. The development length: where the centreline speed reaches 99 % of its fully developed value.
5. A 3-mesh study (10, 20 and 40 cells across the radius) for dp/dx and $\tau_w$.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, and what you should see, is at the end of the Solution tab.

1. **PP1 · See the whole pipe** (F20). Your mesh is half a pipe section. Mirror the display about the axis and show contours of velocity magnitude over the full diameter.
2. **PP2 · Profile at x = 12 m** (F18, F03). Make a cross-section at x = 12 m as an iso-surface (not a line this time), plot u against r and overlay the exact profile from the reference file.
3. **PP3 · How does Fluent count an axisymmetric case?** (F13, F20). Report the area of the inlet and the mass flow rate through it. Compare each with the full-pipe value (πR², ρŪπR²) and with the value per radian. Which one does Fluent give? Write the answer on your case sheet: it matters for every force and flow rate you report in an axisymmetric case.
4. **PP4 · Force balance on a slice** (F19, F21). Cut out the part of the wall between x = 9 and 13 m, and the two cross-sections at its ends. From the average wall shear on that wall strip and the average pressures on the two sections, check that the pressure force equals the friction force (deliverable 3).
5. **PP5 · Development along the axis** (F02). Plot u along the axis boundary from inlet to outlet and read where it reaches 99 % of its developed value.

**Extra practice (optional).** Not needed here, but these practise skills used later.

- **E1 · A custom field function for the friction factor** (F22). Define f = 8τw/(ρŪ²) as a custom field function and plot it along the wall. Where does it reach 64/Re?
- **E2 · Volume integral** (F51). Report the volume of the fluid zone. Is it the full pipe volume or per radian? Does that agree with what you found in PP3?
- **E3 · Pressure along the axis** (F02). Plot static pressure along the axis. Where does the straight-line part start, and why does the entrance region lose more pressure than the developed part?

</div>
<div class="q-aside">

![Pipe of diameter 1 m and length 15 m with uniform inlet velocity, outlet at zero gauge pressure, no-slip wall and the axis of symmetry; report lines at x = 9 and 13 m.](./fig/p03-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L1-P03-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **dp/dx, $\tau_w$, centreline speed:** within 1 % of the exact values with 20 or more cells across the radius.
- **Force balance:** (−dp/dx)·R / (2τw) between 0.99 and 1.01. Why: it is an exact consequence of the momentum equation. If yours is off, something in the setup or the solver is wrong, however good the profile looks.
- **Mesh study:** observed order between 1.7 and 2.3.

</div>

<p class="muted" style="font-size:13px">Item 3 is not busywork. On this problem a perfectly converged run can show a beautiful profile and still have the wrong pressure drop.</p>

</div>
</div>
