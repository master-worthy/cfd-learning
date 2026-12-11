---
type: problem
id: L12-P01
title: Packed-bed plug (porous zone, Ergun coefficients)
level: 12
domain: [fluid]
physics: [laminar, incompressible, steady, porous media]
competencies: [C4, C6, C8]
topics: [porous media, porous zone, Darcy's law, Forchheimer, Ergun equation, permeability, viscous resistance, inertial resistance, superficial velocity, packed bed, cell zone conditions, Richardson extrapolation]
time: 1-2 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact pressure drop of the Darcy–Forchheimer model with the Ergun coefficients, derived on the Solution tab; Ergun, S. (1952), Fluid flow through packed columns, Chem. Eng. Prog. 48(2):89–94 (equation as quoted in standard texts, original not opened)"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution of the porous-zone model, derived on the page (script included). The Ergun equation sets the coefficients; it is not graded against experiments."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "simpleFoam with explicitPorositySource, 2 velocities × 4 meshes, OpenFOAM ESI v2412 (cloud, 2026-12-11). v2606 run pending."
  foundation: "foamRun incompressibleFluid with the porosityForce fvModel, the same 8 runs, Foundation OpenFOAM v13 (cloud, 2026-12-11): same as ESI to all printed digits."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L12P01_fluent_meshes.zip, label: "Channel 1 m × 0.1 m, 50×1 and 100×1 cells; cell zones upstream, porous, downstream; zones inlet, outlet, walls", tracks: [C, S], type: Fluent .msh}
  - {file: L12P01_openfoam_ESI.zip, label: "Porous plug, openfoam.com syntax (simpleFoam, fvOptions explicitPorositySource)", tracks: [C, S], type: OpenFOAM case}
  - {file: L12P01_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleFluid, fvModels porosityForce)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L12P01_reference_data.zip, label: "Exact values, run summaries and cell data, the exact-solution script", tracks: [all], type: CSV / Python}
check:
  - {key: inv_alpha, label: "Viscous resistance 1/α (1/m²)"}
  - {key: C2, label: "Inertial resistance C2 (1/m)"}
  - {key: dp_05, label: "Pressure drop across the plug at U = 0.5 m/s (Pa)"}
  - {key: dp_2, label: "Pressure drop across the plug at U = 2 m/s (Pa)"}
related: [L1-P02, methods/gci]
---

<div class="q-grid">
<div>

**Problem.** Air flows through a channel that is filled, over part of its length, with a bed of packed spheres: a filter, a catalyst bed or a heat-storage bed. Nobody meshes every sphere. Instead the bed becomes a **porous zone**: ordinary fluid cells with an extra momentum sink that stands for the drag of the packing. Your job is to turn the bed's physical data into the solver's resistance coefficients, then check that the solver gives the pressure drop those coefficients imply.

The channel walls are frictionless (slip), so the only pressure drop is across the bed, and the answer is exact.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel | 0 ≤ x ≤ 1, height 0.1, 2D | m |
| Packed bed (porous zone) | 0.4 ≤ x ≤ 0.6 (length L = 0.2) | m |
| Sphere diameter D_p | 2 | mm |
| Bed porosity ε | 0.4 | – |
| Air | ρ = 1.225 kg/m³, μ = 1.7894 × 10⁻⁵ Pa s | – |
| Inlet superficial velocity U | 0.5 and 2 (two runs) | m/s |
| Walls | slip (zero shear) | – |
| Outlet | gauge pressure 0 | Pa |

Use the **Ergun equation** for the resistance of the bed:

$$\frac{\Delta p}{L} = \frac{150\,\mu (1-\varepsilon)^2}{\varepsilon^3 D_p^2}\,U + \frac{1.75\,\rho (1-\varepsilon)}{\varepsilon^3 D_p}\,U^2$$

## Deliverables

1. The viscous resistance 1/α and the inertial resistance C2 for the solver.
2. The pressure drop across the bed at U = 0.5 and 2 m/s, and how much of each is viscous.
3. A mesh study of the pressure drop on at least three meshes, with Richardson extrapolation.
4. Velocity and pressure along the channel.

## Post-processing exercises

1. **PP1 · Pressure along the channel** (F03). Static pressure along y = 0.05: flat, linear through the bed, flat.
2. **PP2 · Velocity through the bed** (F03). x velocity along the same line. What should it be, and what do you see at the two faces of the bed?
3. **PP3 · Fit the coefficients back** (F11). From your two pressure drops alone, solve for 1/α and C2. Do you get the Ergun values back?

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **1/α and C2:** within 0.1 % of the exact values. Why: they are arithmetic from the Given data; a larger difference is a units slip (mm against m) or the wrong form of the inertial term.
- **Pressure drops:** within 1 % on your finest mesh. Why: a solver that takes the coefficients correctly gives the exact drop; the OpenFOAM cases show a first-order error at the faces of the bed that is below 1 % with 80 cells across the bed (see the Answer key).

</div>

<p class="muted" style="font-size:13px">The velocity you set at the inlet is the superficial velocity: flow rate divided by the full channel area, with no allowance for the packing.</p>

</div>
</div>
