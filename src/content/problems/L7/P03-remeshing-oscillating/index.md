---
type: problem
id: L7-P03
title: Remeshing (cylinder oscillating in fluid at rest)
level: 7
domain: [fluid]
physics: [laminar, incompressible, dynamic mesh, remeshing, transient]
competencies: [C3, C7, C8]
topics: [remeshing, unified remeshing, local cell remeshing, sizing function, Mesh Scale Info, smoothing, quadratic inverseDistance, Morison equation, added mass coefficient, drag coefficient, Keulegan-Carpenter number, Fourier averaging]
time: 3-4 h
difficulty: 4
tracks: [C, S]
source: {name: "Published 2D and 3D simulations at KC = 5, β = 20, collected in Table 3 of arXiv 2103.06210 (Zhao & Cheng 2014; Uzunoğlu et al. 2001; Nehari et al. 2004)", url: "https://arxiv.org/abs/2103.06210"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: amber, results: 0}
notes:
  answer: "Reference band of C_m and C_d from four published simulations (arXiv 2103.06210, Table 3, opened 2026-12-11)."
  fluent_paths: "Remeshing method names checked against the 2025 R2 help; parameter labels marked check."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "pimpleFoam with displacementLaplacian (quadratic inverseDistance), ESI v2412 (cloud, 2026-12-11). v2606 pending."
  foundation: "foamRun incompressibleFluid with the same mesh motion, Foundation v13 (cloud, 2026-12-11)."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L7P03_fluent_meshes.zip, label: "Triangle meshes of the cylinder (R = 0.05 m) inside a circular far wall (R_b = 1.5 m): 7 338 and 12 246 cells, zones cylinder and outer (walls); periodic velocity profile of the cylinder", tracks: [C, S], type: Fluent .msh}
  - {file: L7P03_openfoam_ESI.zip, label: "oscillatingCylinder: O-grid (20 480 cells), displacementLaplacian, pimpleFoam, forces", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P03_openfoam_Foundation.zip, label: "oscillatingCylinder for foamRun (v13/v14)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P03_reference_data.zip, label: "Force histories, the Fourier-averaging script and the summary", tracks: [all], type: CSV}
check:
  - {key: cm, label: "Added mass (inertia) coefficient C_m from Fourier averaging (–)"}
  - {key: cd, label: "Drag coefficient C_d from Fourier averaging (–)"}
related: [L7-P02, L7-P10, L7-P08]
---

<div class="q-grid">
<div>

**Problem.** A cylinder is moved to and fro through fluid that is otherwise at rest. Its amplitude is 0.8 diameters, much larger than the cells near its wall, so the mesh round it must change shape a lot. Fluent's answer to large motion is **remeshing**: cells that get too big or too skewed are replaced by new ones, and the solution is interpolated onto them.

Find the in-line force on the cylinder and split it, as Morison did, into a part in phase with the acceleration (added mass) and a part in phase with the velocity (drag). Compare the two coefficients with published simulations.

## Given data

| Item | Value | Unit |
|---|---|---|
| Cylinder | diameter D = 0.1, centre starts at the origin | m |
| Far wall | circle of radius R_b = 1.5 (15 D), fixed, no slip | m |
| Fluid | ρ = 1, ν = 0.001, at rest at t = 0 | kg/m³, m²/s |
| Cylinder motion | x_c(t) = −A sin(2πft), A = 0.0796 (= 5D/2π), f = 2; so its velocity is u = −U₀ cos(2πft), U₀ = 1 | m, Hz, m/s |
| Numbers | Re = U₀D/ν = 100, KC = U₀/(fD) = 5, β = Re/KC = 20 | – |
| Run | 6 periods (3 s); use the last 4 | s |

## Deliverables

1. The in-line force F_x(t) per metre of depth for the last 4 periods.
2. C_m and C_d by Fourier averaging over those periods:
   C_m = −⟨F_x a⟩ / (½ ρ (πD²/4) A² ω⁴) and C_d = −⟨F_x u⟩ / ((2/3π) ρ D U₀³), where a and u are the cylinder's acceleration and velocity, ω = 2πf and ⟨ ⟩ is the time average.
3. How often did the mesh remesh, where, and does the force history show a jump when it does?
4. Repeat with smoothing only (no remeshing). Does the mesh survive this motion here? Why, when it did not in L7-P02?

## Post-processing exercises

How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · The mesh at the turning points** (F01). Show the mesh near the cylinder at x_c = −A and at x_c = +A.
2. **PP2 · Force against time** (F46). Plot F_x with the Morison fit on top.
3. **PP3 · Vortices** (F01). Contour the vorticity at a turning point: two vortices that the cylinder runs back into.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **C_m:** inside the band of the published simulations, widened by about 3 % on each side.
- **C_d:** the same.

Why: the published values spread over about 5 % (different codes, domains and meshes); the extra margin is for a practice mesh and for the interpolation of remeshing. The bands are on the Answer key.

</div>

</div>
</div>
