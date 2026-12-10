---
type: problem
id: L4-P05
title: Sliding mesh in a Couette gap
level: 4
domain: [fluid]
physics: [laminar, incompressible, moving mesh, transient]
competencies: [C4, C5, C6, C7]
topics: [sliding mesh, arbitrary mesh interface, AMI, non-conformal interface, rotating zone, solid-body mesh motion, moving wall, circular Couette flow, torque]
time: 2-3 h
difficulty: 2
tracks: [C, S]
source: {name: "Exact circular Couette solution (as in L4-P04), derived on the Solution tab"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending. Fluent meshes (two cell zones, interface pair) converted from the OpenFOAM blockMesh; not yet read in Fluent."
  esi: "pimpleFoam with a rotating inner ring and a cyclicAMI interface, five runs, OpenFOAM ESI v2412 (cloud, 2026-12-09). Run on v2606 pending."
  foundation: "Non-conformal coupling case for v13/v14 run with Foundation OpenFOAM v13 (cloud, 2026-12-09), five runs: torque within 0.02 % of exact on N4."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L4P05_fluent_meshes.zip, label: "Two rings, 2 160 and 8 640 cells; cell zones rotor and stator; interface zones AMI1 and AMI2 at r = 0.75 m", tracks: [C, S], type: Fluent .msh}
  - {file: L4P05_openfoam_ESI.zip, label: "Sliding Couette case, openfoam.com syntax (two rings, cellZone rotor, cyclicAMI, solidBody rotatingMotion, pimpleFoam)", tracks: [C, S], type: OpenFOAM case}
  - {file: L4P05_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun incompressibleFluid, createNonConformalCouples, solidBody mover)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L4P05_reference_data.zip, label: "Run results, GCI table, torque histories, velocity fields", tracks: [all], type: CSV}
check:
  - {key: torque, label: "Steady torque on the inner cylinder per metre of length (N·m/m)"}
  - {key: u_mid, label: "Azimuthal velocity at r = 0.75 m, on the sliding interface (m/s)"}
related: [L4-P04]
---

<div class="q-grid">
<div>

**Problem.** Rotating machines (mixers, pumps, turbines) are simulated with a sliding mesh: the region around the rotor turns with it, and it meets the fixed region at an interface where the cells do not match. Before you trust such a model on a pump, check it on a flow with a known answer.

Take the circular Couette flow of L4-P04: the gap between a rotating inner cylinder and a fixed outer one. Split the mesh at mid-gap. Let the inner ring of cells rotate with the inner cylinder and keep the outer ring fixed, with a sliding interface between them. The physics is unchanged, so the exact steady solution still holds. Any difference is a numerical error of the method.

## Given data

| Item | Value | Unit |
|---|---|---|
| Inner cylinder | radius R₁ = 0.5, rotating at Ω = 1 rad/s | m |
| Outer cylinder | radius R₂ = 1, at rest | m |
| Sliding interface | r = 0.75; the inner ring of cells rotates at Ω | m |
| Kinematic viscosity ν | 0.05 | m²/s |
| Density ρ | 1 | kg/m³ |
| Reynolds number Ω R₁ (R₂ − R₁) / ν | 5 | – |
| Start | fluid at rest; run until steady | – |

Use different numbers of cells round the circle on the two sides of the interface, so that it is genuinely non-conformal.

## Deliverables

1. The torque on the inner cylinder per metre of length against time, until it is steady.
2. The steady torque and the azimuthal velocity on the interface (r = 0.75 m).
3. The velocity error across the gap: is there a jump or a kink at the interface?
4. A 3-mesh study (refine the time step with the mesh).

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Watch the mesh move** (F48). Display the mesh at two times and see the rotor slide past the stator.
2. **PP2 · Torque against time** (F46, F40). Monitor the inner-wall moment during the run.
3. **PP3 · Velocity across the interface** (F47, F02). Plot u_θ across the gap at one time and look for a jump or kink at r = 0.75 m.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Animation with the mesh** (F43). Animate velocity contours with the mesh edges drawn.

</div>
<div class="q-aside">

![Schematic of the Sliding mesh in a Couette gap problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l4p05-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L4-P05-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **Steady torque:** within 0.5 %.
- **$u_{\theta}$ at r = 0.75 m:** within 1 %.

Why: on the same meshes the fixed-mesh solution of L4-P04 is within 0.3 %; a sound sliding interface should not add more than that.

</div>

<p class="muted" style="font-size:13px">In Fluent the inner cylinder is a moving wall that moves with the adjacent cell zone (relative velocity 0); in OpenFOAM it is a movingWallVelocity patch on the rotating cells.</p>

</div>
</div>
