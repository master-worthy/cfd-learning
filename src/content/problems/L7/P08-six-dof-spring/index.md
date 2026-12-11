---
type: problem
id: L7-P08
title: Six DOF (cylinder on a spring, added mass)
level: 7
domain: [fluid]
physics: [incompressible, dynamic mesh, transient, fluid-structure interaction]
competencies: [C6, C7, C8]
topics: [six DOF, rigid body, one DOF translation, spring, added mass, fluid-body coupling, implicit six DOF, acceleration relaxation, sixDoFRigidBodyMotion, linearSpring, DEFINE_SDOF_PROPERTIES]
time: 2-3 h
difficulty: 3
tracks: [C, S]
source: {name: "Exact: potential-flow added mass of a cylinder in a concentric annulus, derived on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact small-amplitude solution derived on the page."
  fluent_paths: "Six DOF labels checked against the 2025 R2 help where marked; the UDF macro names wait for the owner's manual."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "pimpleFoam with sixDoFRigidBodyMotion and a linearSpring restraint, 5 runs, ESI v2412 (cloud, 2026-12-11). v2606 pending."
  foundation: "foamRun incompressibleFluid with the sixDoFRigidBodyMotion mover, Foundation v13 (cloud, 2026-12-11)."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L7P08_fluent_meshes.zip, label: "Annulus R = 0.05 m to 0.2 m, 128×30 and 256×60 quads; zones inner (the cylinder) and outer; six DOF UDF with the spring", tracks: [C, S], type: Fluent .msh}
  - {file: L7P08_openfoam_ESI.zip, label: "springCylinder, openfoam.com syntax (sixDoFRigidBodyMotion, line and orientation constraints, linearSpring)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P08_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (mover motionSolver sixDoFRigidBodyMotion)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L7P08_reference_data.zip, label: "Centre-of-mass histories and period tables of all runs", tracks: [all], type: CSV}
check:
  - {key: period, label: "Period of the oscillation (s)"}
  - {key: ca, label: "Added mass divided by the cylinder's mass (–)"}
related: [L7-P01, L7-P02, L7-P09]
---

<div class="q-grid">
<div>

**Problem.** In a six DOF simulation the flow moves the body: the solver integrates Newton's laws for the body with the fluid forces, every time step. The simplest test with an exact answer is a body on a spring. In a vacuum it oscillates with period 2π√(m/k). In a fluid it must also push the fluid around it, so it behaves as if it were heavier: the *added mass*. Confined fluid makes the added mass larger.

A cylinder sits inside a fixed outer cylinder, mounted on a spring that lets it move up and down only. It is released from rest slightly above its equilibrium. Find the period of the oscillation and compare it with the exact potential-flow answer.

## Given data

| Item | Value | Unit |
|---|---|---|
| Cylinder | radius R = 0.05, centred at the origin; moves along y only, no rotation | m |
| Outer wall | radius R_b = 0.2, fixed, slip | m |
| Fluid | ρ = 1 kg/m³, ν = 10⁻⁷ m²/s (practically inviscid) | – |
| Cylinder mass | equal to the displaced fluid: ρπR² per metre of depth (density ratio 1) | kg/m |
| Spring | k = 0.661467 N/m per metre of depth; equilibrium 0.0025 m below the start | – |
| Start | at rest, centre at y = 0 (0.0025 m = R/20 above equilibrium) | m |
| Gravity | none | – |
| Run | 3 s | s |

## Deliverables

1. The cylinder's position against time, for three periods.
2. The period, and from it the added mass divided by the cylinder's mass. Compare both with the exact values.
3. Repeat with the body updated only once per time step (no iteration between the flow and the body). What happens?
4. Repeat on a finer mesh with a smaller time step.

## Post-processing exercises

How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Position against time** (F46). Write the centre of gravity every step and plot it with the exact cosine and the vacuum cosine.
2. **PP2 · The flow round the moving body** (F01). Contour the pressure and draw velocity vectors at the moment of largest speed.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Period:** within 1 %.
- **Added mass ratio from your period:** within 3 %.

Why: the reference run on 3 840 cells is within 0.13 % in period. A run that ignores the fluid gives 0.685 s (31 % short); one with the unconfined added mass (C_a = 1) gives 0.97 s.

</div>

</div>
</div>
