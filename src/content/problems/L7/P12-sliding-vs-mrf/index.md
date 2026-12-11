---
type: problem
id: L7-P12
title: Sliding mesh vs MRF vs moving wall (eccentric journal bearing)
level: 7
domain: [fluid]
physics: [laminar, incompressible, Stokes flow, rotating machinery, moving reference frame, sliding mesh]
competencies: [C3, C7, C8]
topics: [MRF, frame motion, mesh motion, sliding mesh, non-conformal interface, cyclicAMI, nonConformalCyclic, rotatingWallVelocity, journal bearing, Stokes flow, Wannier solution, torque]
time: 3 h
difficulty: 3
tracks: [C, S]
source: {name: "Exact Stokes solution for eccentric rotating cylinders (Wannier 1950, Q. Appl. Math. 8), as coded in the Basilisk test wannier.c", url: "http://basilisk.fr/src/test/wannier.c"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: amber, results: 0}
notes:
  answer: "Torque from Wannier's exact velocity field (formulas from the Basilisk test, opened 2026-12-11), integrated by tools/wannier_exact.py; checked against the concentric limit."
  fluent_paths: "Frame Motion, Mesh Motion and Mesh Interfaces checked against the 2025 R2 help."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "simpleFoam (wall, MRF) and pimpleFoam with cyclicAMI (sliding), ESI v2412 (cloud, 2026-12-11). v2606 pending."
  foundation: "foamRun incompressibleFluid: wall, MRF, sliding with nonConformalCyclic, Foundation v13 (cloud, 2026-12-11)."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L7P12_fluent_meshes.zip, label: "Eccentric bearing, quad meshes 160×24 and 320×48: cell zones rotor and stator, walls inner and outer, interface pair rotor-interface / stator-interface", tracks: [C, S], type: Fluent .msh}
  - {file: L7P12_openfoam_ESI.zip, label: "bearing-wall, bearing-mrf, bearing-sliding (cyclicAMI)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P12_openfoam_Foundation.zip, label: "bearing-wall, bearing-mrf, bearing-sliding (nonConformalCyclic) for foamRun (v13/v14)", tracks: [C, S], type: OpenFOAM case}
  - {file: L7P12_reference_data.zip, label: "Torque histories, the exact-solution script and the summary", tracks: [all], type: CSV}
check:
  - {key: torque, label: "Torque on the inner cylinder per metre of depth (N m/m, ρ = 1)"}
related: [L4-P05, L4-P04, L7-P10]
---

<div class="q-grid">
<div>

**Problem.** There are four ways to make a part turn in a CFD model: turn its wall only (moving wall), solve the zone round it in a rotating frame (MRF, Fluent's **Frame Motion**), turn the zone's mesh with it (sliding mesh, **Mesh Motion**), or move the mesh as a dynamic mesh rigid body. For a part that is round and turns about its own axis, all of them must give the same answer. This problem checks that each set-up is right against an exact solution.

The shaft of a journal bearing (radius 0.02 m) turns inside a fixed bush (radius 0.04 m) whose centre is 0.01 m away: the shaft is off-centre by half the mean gap. The flow is so slow that inertia does not matter (Stokes flow), and Wannier found the exact solution in 1950. Find the torque on the shaft with each method.

## Given data

| Item | Value | Unit |
|---|---|---|
| Shaft (inner cylinder) | radius r₁ = 0.02, centre (0, −0.01), turns counter-clockwise at Ω = 1 | m, rad/s |
| Bush (outer cylinder) | radius r₂ = 0.04, centre (0, 0), fixed | m |
| Rotor zone | ring r₁ < r < 0.026 round the shaft's centre (for MRF and sliding) | m |
| Fluid | ρ = 1, ν = 0.01 | kg/m³, m²/s |
| Reynolds number | Ω r₁ (r₂ − r₁)/ν = 0.04 | – |

## Deliverables

1. The torque on the shaft per metre of depth with (a) a moving wall on a static mesh, (b) MRF on the rotor zone, (c) a sliding rotor zone, steady or settled.
2. Compare each with the exact value and with the concentric bearing (same radii, no offset). How much does the offset raise the torque?
3. For MRF: what is the velocity of the shaft wall relative to the rotor zone, and what would happen if you set it as an absolute velocity of zero?
4. Why are MRF and sliding exact here, and when would they differ?

## Post-processing exercises

How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Streamlines** (F01). Draw streamlines of the steady flow.
2. **PP2 · Velocity across the interface** (F40). Plot the tangential velocity along a line from the shaft to the bush through the narrow gap and through the wide gap.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Torque, each method:** within 1 % of the exact value.
- **Methods against each other:** within 0.3 % on the same mesh.

Why: on the 3 840-cell reference mesh all three methods are within 0.22 % of the exact torque, in both OpenFOAM versions. A shaft wall left at rest in the absolute frame inside the MRF zone gives no flow and no torque at all.

</div>

</div>
</div>
