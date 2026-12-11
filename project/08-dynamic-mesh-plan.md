# 08 · Level 7 · Dynamic and moving meshes (proposed syllabus)

Status: **proposal, 2026-12-10**. Not yet in PLAN.md or tracker.csv (scope change needs the owner's yes). Nothing here is built.

Goal: a set of problems that, taken together, makes the learner use **every dynamic mesh option in Ansys Fluent 2025 R2**, with the OpenFOAM ESI and Foundation equivalent of each where one exists. Same rules as the rest of the site: answer keys only from exact solutions or opened published sources, Fluent labels only from the 2025 R2 help, figures only from real runs.

## 1. Sources used for the plan

Fluent 2025 R2 User's Guide, §14.6 Using Dynamic Meshes (opened 2026-12-10): https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_ug/flu_ug_sec_dynamic_using.html
Anchors seen on that page (add to `05-fluent-doc-index.md` when a problem uses them):

| Topic | Anchor |
|---|---|
| Model parameters | `#flu_ug_dynam_mesh_model_pars` |
| Update methods | `#flu_ug_dynam_mesh_update` |
| Diffusion smoothing (boundary distance / cell volume) | `#flu_ug_dyna_diff_smooth_bound`, `#flu_ug_dyna_diff_smooth_vol` |
| Spring smoothing | `#flu_ug_spring_smooth_meth` |
| Linearly elastic solid smoothing | `#flu_ug_linsolid_smooth_meth` |
| Radial basis function smoothing, local | `#flu_ug_rbf_smooth_meth`, `#flu_ug_rbf_smooth_meth_loc` |
| Smoothing from reference position | `#flu_ugbook_rqm_lxf_x5` |
| Laplacian smoothing | `#flu_ug_laplacian_smooth_meth` |
| Boundary layer smoothing | `#flu_ug_boundary_layer_smooth_meth` |
| Dynamic layering | `#flu_ug_dynam_layer_meth` |
| Remeshing (unified, methods-based) | `#flu_ug_remesh_meth` |
| Face region remeshing | `#flu_ug_face_region_remesh_meth` |
| 2.5D surface remeshing | `#flu_ug_two_five_d_remesh_meth` |
| Feature detection | `#flu_ug_dynam_sec_feature_detection` |
| In-cylinder | `#flu_ug_dynam_sec_set_in_cyl_par` |
| Six DOF | `#flu_ug_dynam_sec_set_sixdof_par` |
| Implicit update | `#flu_ug_dynam_sec_set_imp_up` |
| Contact detection | `#flu_ug_dynam_sec_set_contact_det` |
| Events | `#flu_ug_sec_move_dynamic_events` |
| Dynamic zones / deforming motion / BL deformation smoothing | `#flu_ug_sec_move_dynamic_zones`, `#flu_ug_sec_dynam_deform_motion`, `#flu_ug_sec_dynam_bl_smoothing` |
| Preview | `#flu_ug_dynam_mesh_preview` |
| Steady-state dynamic mesh | `#flu_ug_sec_dynamic_steadystate` |

Still to open in step 1 of each problem: Theory Guide dynamic mesh chapter (GCL, mesh velocity), sliding mesh and six DOF theory; User's Guide sections on sliding meshes / mesh interfaces, overset meshes, MRF / cell zone Frame Motion and Mesh Motion; UDF Manual macros (DEFINE_CG_MOTION, DEFINE_GRID_MOTION, DEFINE_GEOM, DEFINE_SDOF_PROPERTIES, DEFINE_DYNAMIC_ZONE_PROPERTY, DEFINE_CONTACT); OpenFOAM ESI and Foundation source/tutorials for each motion solver named below. Labels the plan names but has not confirmed in 2025 R2 are marked **(confirm)**.

## 2. Problem list

Order runs from "one option, exact answer" to "many options, published benchmark". Every problem has the usual Question · Answer key · Solution · Results tabs and Fluent + ESI + Foundation versions unless marked.

| ID | Problem | Reference (answer key) | Fluent options practised | OpenFOAM ESI / Foundation |
|---|---|---|---|---|
| L7-P01 | **Free-stream preservation in a deforming box**: uniform flow through a channel whose walls move as a rigid pair while inlet/outlet faces stretch | Exact: velocity stays uniform, pressure constant (geometric conservation law). Error = method error | Enable Dynamic Mesh; zone types Stationary / Rigid Body / Deforming; Geometry Definition (plane); motion by transient **profile** and by **expression (confirm)**; Display Zone Motion, Preview Mesh Motion; Mesh Scale Info; Moving Mesh Courant Number | ESI `dynamicMotionSolverFvMesh` + `displacementLaplacian`; Foundation `mover { type motionSolver; }` + `velocityLaplacian`; `moveDynamicMesh` preview |
| L7-P02 | **Smoothing shoot-out: cylinder oscillating across a stream**, small amplitude (A/D = 0.2, lock-in) | Guilmineau & Queutey 2002, J. Fluids Struct. (confirm tables/figures) | All smoothing methods on the same case: Spring/Laplace (spring constant factor, Laplace node relaxation, element selection), Diffusion (boundary distance vs cell volume, diffusion parameter, generalized boundary distance), Linearly Elastic Solid (Poisson's ratio), Radial Basis Function (+ local smoothing), Smoothing From Reference Position, Boundary Layer smoothing on the prism layer; smoothing linear solver controls; DEFINE_CG_MOTION UDF vs profile. Metric: lift amplitude and worst cell quality over a cycle per method | ESI: diffusivities `uniform`, `inverseDistance`, `quadratic inverseDistance`, `inverseVolume`; `displacementSBRStress` (elastic analogue); `solidBody` on the cylinder patch via `oscillatingDisplacement`. Foundation: same diffusivities, `velocityLaplacian`. RBF has no standard equivalent (foam-extend only), said so on the page |
| L7-P03 | **Remeshing: cylinder oscillating in fluid at rest**, Re = 100, KC = 5 (amplitude ≈ 0.8 D, too large for smoothing alone) | Published Fourier-averaged C_m 1.40–1.47 and C_d 2.02–2.10 at KC = 5, β = 20 (Table 3 of arXiv 2103.06210, collecting Zhao & Cheng 2014, Uzunoğlu et al. 2001, Nehari et al. 2004; opened 2026-12-11) | Unified Remeshing (default) vs Methods-Based: Local Cell, Zone (cell zone) remeshing; Sizing Function (resolution, variation, rate); Size Remeshing Interval; Max Cell Skewness; Min/Max Length Scale; Must Improve Skewness (confirm); interpolation error after remesh shown in force history | ESI and Foundation: no automatic remeshing; with the far wall 15 D away, Laplacian smoothing (quadratic inverseDistance) copes with the 0.8 D amplitude (checked), and the page points to overset (L7-P10) for motion smoothing cannot follow |
| L7-P04 | **Dynamic layering: a piston in a closed tube** (1) slow compression, (2) piston started impulsively | (1) Isentropic p·V^γ = const; (2) exact piston-driven shock (shock speed from Rankine–Hugoniot, as in L4-P02) | Layering: Height Based vs Ratio Based, Split Factor, Collapse Factor, ideal layer height on the moving face; layering face zone setup; density-based vs pressure-based transient | ESI: `layerAdditionRemoval` topo changer (`movingConeTopoFvMesh` pattern) (confirm current class); Foundation: no layering mover in v13/v14 (confirm), use `meshToMesh` or stretching only, said so |
| L7-P05 | **In-cylinder: motored axisymmetric cylinder with slider-crank piston and one poppet valve** | Exact slider-crank kinematics + isentropic compression with valves closed (trapped-mass check); mass balance through valve when open | In-Cylinder option: crank shaft speed, starting crank angle, crank period, crank angle step size, crank radius, connecting rod length, piston pin offset, piston stroke cutoff/limits (confirm names); valve lift **profile**; **Events** (valve closing/opening by crank angle: change zone type, activate/deactivate interface); layering + local remeshing together; Feature Detection | ESI: `engineMesh` / `layeredEngineMesh` and `engineTime` (crank-angle time) (confirm); Foundation v11+: `multiValveEngine` mover (confirm) |
| L7-P06 | **2.5D and face-region remeshing: plunger displacing liquid from an extruded chamber** (3D) | Exact volume conservation: outlet flow = plunger speed × plunger area at every instant (incompressible) | 2.5D Surface Remeshing on an extruded wedge/prism mesh vs Local Face and Face Region remeshing on a tet mesh; Feature Detection (feature angle); remeshing on deforming boundaries; parallel load balance note | ESI / Foundation: `displacementLaplacian` with `solidBody` patch; no 2.5D concept (said so) |
| L7-P07 | **UDF-driven wall deformation with Periodic Displacement: peristaltic pumping** in a 2D channel | Shapiro, Jaffrin & Weinberg 1969, JFM 37 (long-wavelength, Stokes limit: flow rate vs pressure rise, exact) | User-Defined zone type with DEFINE_GRID_MOTION; Deforming zone with DEFINE_GEOM geometry; **Periodic Displacement** option with periodic boundaries; smoothing with deforming walls; compiled vs interpreted UDF | ESI: `codedFixedValue` `pointDisplacement` (or `uniformFixedValue` with a Function1) + cyclic patches; Foundation: same with `velocityLaplacian` |
| L7-P08 | **Six DOF: a cylinder on a spring inside a fixed outer cylinder** (built 2026-12-11; replaces the settling cylinder, which had no openable reference) | Exact: potential-flow added mass in a concentric annulus, period 2π√((m+m_a)/k) | Six DOF option; Six DOF properties (mass, moment of inertia, 2D), gravity, one-DOF translation / constraints (confirm labels), motion history output, cg reports; Implicit Six DOF; remeshing + smoothing with a free body | ESI: `sixDoFRigidBodyMotion` (constraints `line`, `orientation`; `accelerationRelaxation`) or `rigidBodyMotion`; Foundation: `sixDoFRigidBodyMotion` (`libsixDoFRigidBodyMotion.so`) |
| L7-P09 | **Implicit update: elastically mounted cylinder in vortex-induced vibration** (1-DOF, spring + damper), low mass ratio | Published low-Re VIV data, e.g. Placzek, Sigrist & Hamdouni 2009 (confirm) | Implicit Update (update interval, motion relaxation, residual/convergence criteria); one-DOF translation with spring (built-in if 2025 R2 has it, else DEFINE_SDOF_PROPERTIES external force) (confirm); demonstrate divergence without implicit update at low mass ratio | ESI / Foundation: `sixDoFRigidBodyMotion` with `restraints { linearSpring; linearDamper; }`, PIMPLE outer correctors as the implicit coupling |
| L7-P10 | **Overset meshes: L7-P03 and L7-P08 again on overset grids** | Same references as P03 and P08; must match the remeshed runs | Overset interface; component vs background meshes; donor priority, overlap minimization, hole cutting, dead/orphan cells (report count), overset with rigid motion and with Six DOF; overset vs remeshing cost and accuracy (confirm Student-licence availability) | ESI: `dynamicOversetFvMesh`, `overPimpleDyMFoam`, `oversetPatch`, `setFields` zoneID; Foundation: no overset (said so; NCC + mesh motion is its alternative) |
| L7-P11 | **Contact detection: a flap check valve closing under reverse flow** | Exact after closure: flow through the valve exactly zero; before closure, quasi-steady force balance from the run itself (no external reference) — answer key covers closure time window only if a published case is found (confirm) | Contact Detection: contact zones, proximity threshold, flow control in the contact region (confirm labels), **Events** triggered by contact, DEFINE_CONTACT UDF; one-DOF rotation Six DOF with limits; with overset vs with smoothing/remeshing | ESI: overset + `sixDoFRigidBodyMotion` with `orientation`/`axis` constraint; no built-in contact (said so). Foundation: not covered |
| L7-P12 | **Sliding mesh vs MRF vs moving wall vs dynamic rigid body: rotating inner cylinder of an eccentric journal bearing** (Stokes flow) | Exact Stokes solution for the eccentric annulus (Wannier 1950; torque and side force) (confirm) | Cell Zone **Frame Motion** (MRF) vs **Mesh Motion** (sliding, follows L4-P05) vs moving wall vs Dynamic Mesh rigid body; mesh interface options Matching, Periodic Repeats, Coupled Wall, Mapped (confirm labels); "relative to adjacent cell zone" wall motion; frozen-rotor vs time-averaged comparison | ESI: `MRFProperties`, `solidBody rotatingMotion` + `cyclicAMI`; Foundation: `MRF` fvModel and `solidBody` + NCC |
| L7-P13 | **Capstone FSI: elastic flag behind a cylinder** (FSI1 steady, FSI2 periodic) | Turek & Hron 2006 benchmark (tip displacement, lift/drag; opened in step 1) | **Steady-State Dynamic Mesh** (FSI1); intrinsic FSI with the Structural model or System Coupling (confirm Student availability); Implicit Update; Linearly Elastic Solid or RBF smoothing with Boundary Layer smoothing; remeshing off vs on | ESI: `solids4foam` is third-party (link only); Foundation: `solid` + `fluid` multi-region is not structural FSI (said so). Fluent-only unless a standard solver is confirmed |
| L7-P14 | **Free surface + six DOF: heave decay of a floating circular cylinder** (or wedge water entry) | Ito 1977 heave-decay experiment, or Zhao & Faltinsen 1993 wedge entry (confirm which is accessible) | VOF (from Level 5) with Six DOF and Implicit Update; smoothing + remeshing vs overset; motion history output | ESI: `interFoam` with `dynamicMotionSolverFvMesh` + `sixDoFRigidBodyMotion` (`floatingObject` tutorial pattern, not copied); Foundation: `foamRun incompressibleVoF` with the same motion solver |

Fourteen problems. A shorter core set if time is tight: **P01, P02, P03, P04, P05, P08, P10, P12** covers every Fluent mesh-update method and every option except Periodic Displacement, 2.5D, Contact Detection, Steady-State Dynamic Mesh and FSI.

## 3. Coverage check (Fluent 2025 R2 dynamic mesh options → problem)

| Fluent option | Problem(s) |
|---|---|
| Dynamic Mesh on/off, zone types Stationary / Rigid Body / Deforming / User-Defined | P01, P07 (User-Defined), all |
| System Coupling zone type | P13 |
| Motion by profile / expression / DEFINE_CG_MOTION / DEFINE_GRID_MOTION / DEFINE_GEOM | P01, P02, P05, P07 |
| Geometry definition (plane, cylinder, user-defined) | P01, P06, P07 |
| Smoothing: Spring/Laplace, Laplacian, Diffusion (both functions), Linearly Elastic Solid, Radial Basis Function (+ local), from reference position, Boundary Layer | P02 (all), reused in P03, P13 |
| Layering: height/ratio based, split/collapse factors | P04, P05 |
| Remeshing: Unified | P03, P05, P08 |
| Remeshing methods-based: local cell, local face, cell zone, face region, 2.5D, sizing function, interval, skewness, length scales | P03, P06 |
| CutCell zone remeshing (in-cylinder) | P05 variant (confirm whether 2025 R2 still offers it) |
| Feature Detection | P05, P06 |
| In-Cylinder | P05 |
| Six DOF (incl. implicit six DOF, one-DOF, constraints, motion history) | P08, P09, P11, P14 |
| Periodic Displacement | P07 |
| Implicit Update | P09, P13, P14 |
| Contact Detection | P11 |
| Events | P05, P11 |
| Preview Mesh Motion, Display Zone Motion, Mesh Scale Info, Moving Mesh Courant | P01, then every problem |
| Steady-State Dynamic Mesh | P13 (FSI1) |
| Overset (with rigid motion, with six DOF, with contact) | P10, P11, P14 |
| Sliding mesh (Mesh Motion), MRF (Frame Motion), mesh interface options | L4-P05 (existing), P12 |

## 4. Shared page

One shared page, **"Dynamic meshes: which method when"**: decision table (motion size × mesh type × topology change → smoothing / layering / remeshing / overset / sliding), GCL in one paragraph, mesh-velocity terms, time-step limits from mesh Courant number, and a Fluent ↔ ESI ↔ Foundation keyword map. Linked from every L7 problem.

## 5. Order of work and dependencies

- Builds after the existing problems are finished (owner's standing rule), unless the owner says otherwise.
- P01 needs nothing new. P10 reuses P03/P08 meshes. P11 builds on P08/P10. P14 needs Level 5 VOF (L5-P01 done on the OpenFOAM side).
- OpenFOAM runs fit the laptop (2D, small meshes) except P06 (3D, ~100–300K cells) and P14.
- Fluent runs need the owner's PC as for every other problem. Student-licence limits to confirm: overset, System Coupling / structural FSI.
