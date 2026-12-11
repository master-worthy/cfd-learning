# 10 · New topic areas (Levels 8–16): coverage check and plan

Status: written 2026-12-10; first batch built 2026-12-11 on the owner's go-ahead ("some problems in the expansion set"): L9-P01, L12-P01, L13-P01. Priority 3 after Level 7 and the micro-drills. Levels 8, 10, 11, 14, 15 and 16 are not started and are not yet in the catalogue.
Assumption: "supersolid" is read as **supersonic / compressible flow**.
IDs: new levels start at **Level 8** (L8-P01 …); Levels 1–7 untouched. Agreed with the micro-drills thread: it stays in Levels 1–6 (L1-P05, L1-P06, L3-P06, L3-P07, L4-P06) and uses DECISIONS 80–89, so this work uses DECISIONS 90 onward. Tracker rows are appended at the end, rebased on pull.
Answer-key rule (unchanged): exact solutions where possible, otherwise published data that is opened and cited. Rows marked (confirm) still need the source opened.

## 1. What Levels 1–7 already cover

| Asked-for area | Already in the site | Gap |
|---|---|---|
| Mesh studies | 3-mesh runs and GCI (Celik 2008) on most problems; Verification methods page | No problem that *teaches* mesh methods: cell types, inflation and y+, refinement ratio, oscillatory convergence, adaptive refinement |
| Multiphase | L5-P01 dam break, L5-P02 rising bubble (VOF), L5-P04 fluidised bed (Eulerian) | Mixture model, phase change, surface tension at rest, cavitation, open channel |
| Particles / DPM | L5-P03 Stokes settling (one-way) | Drag laws beyond Stokes, two-way coupling, wall interaction, erosion, evaporating droplets, cyclone |
| Porous media / porous walls | none | Whole area |
| Airfoils | L2-P04 NACA 0012 (planned, blocked by the NASA TMR certificate) | Inviscid exact airfoil, supersonic airfoil, transonic airfoil, 3D wing |
| Supersonic / compressible | L4-P02 Sod tube, L4-P03 wedge | Nozzles, expansion fans, Fanno/Rayleigh duct flow, transonic |
| Internal flows | L1 channel and pipe, L2-P02 channel, L2-P05 backstep (planned), L6-P02 T-junction | Bends, fittings and loss coefficients, orifice/venturi |
| External flows | L1-P04 flat plate, L4-P01 cylinder | Sphere, 3D bluff body, wing |
| Cryogenics | none | Whole area |
| Sloshing | none (L7-P14 floating body is the nearest) | Whole area |
| HVAC | L3-P02 heated cavity only | Ventilated room, tall cavity, comfort and air age |

## 2. Proposed new levels (outline)

**Level 8 · Meshing and verification** (Fluent UG: Meshing mode, mesh quality, adaption)
- P01 Same problem on quad, tri and poly meshes (Kovasznay flow, exact) — cell type vs error per cell
- P02 Inflation layers and y+: wall-function vs wall-resolved on the L2-P02 channel (Moser DNS)
- P03 GCI done properly: refinement ratios, oscillatory and non-monotone convergence (manufactured solution, exact)
- P04 Solution-adaptive refinement: gradient adaption on the L4-P03 shock (oblique-shock relations); OpenFOAM dynamicRefineFvMesh
- P05 Mesh quality damage: skewed and non-orthogonal meshes on a known flow (exact), corrector settings

**Level 9 · Compressible and supersonic**
- P01 Converging–diverging nozzle, shock-free and with a normal shock (quasi-1D exact) — **built 2026-12-11**
- P02 Prandtl–Meyer expansion corner (exact)
- P03 Fanno flow in a pipe with friction (exact Fanno relations)
- P04 Supersonic diamond airfoil (shock-expansion theory, exact)
- P05 Transonic RAE 2822 case 9 (AGARD AR-138, confirm)

**Level 10 · External aerodynamics and airfoils**
- P01 Inviscid Kármán–Trefftz airfoil (exact conformal-map Cp)
- P02 Sphere at Re 20–300 (Johnson & Patel 1999, confirm; Clift et al. correlations)
- P03 Ahmed body 25° (Lienhart & Becker 2003 data, confirm)
- P04 ONERA M6 wing (Schmitt & Charpin, AGARD AR-138, confirm)

**Level 11 · Internal flows and losses**
- P01 Sudden expansion (Borda–Carnot loss, exact in the limit)
- P02 Curved pipe / 90° bend (Dean flow; Dennis & Ng or Berger et al., confirm)
- P03 Orifice and venturi meters (ISO 5167 discharge coefficients)

**Level 12 · Porous media and porous walls** (Fluent UG: porous media conditions, porous jump)
- P01 Packed-bed plug: Darcy–Forchheimer pressure drop with Ergun coefficients (exact) — **built 2026-12-11**
- P02 Packed bed in a pipe: wall channelling (published data, confirm)
- P03 Channel over a porous wall (Beavers & Joseph 1967, exact with slip coefficient)
- P04 Perforated plate as porous jump vs resolved holes (Idelchik, confirm)

**Level 13 · Multiphase and sloshing** (Fluent UG: VOF, mixture, Eulerian, phase change)
- P01 Free linear sloshing in a rectangular tank (exact natural frequency) — **built 2026-12-11**
- P02 Forced sloshing near resonance (Faltinsen et al. 2000 or a published tank experiment, confirm)
- P03 Static droplet: Laplace pressure jump and spurious currents (exact)
- P04 Settling suspension with the mixture model (Kynch theory, exact)
- P05 Stefan problem, melting/solidification (Neumann exact solution)
- P06 Cavitating flow (Hord 1973 NASA CR-2156 or a hydrofoil case, confirm)

**Level 14 · Particles and sprays (DPM)**
- P01 Projectile with Schiller–Naumann drag (exact ODE)
- P02 Evaporating droplet, d²-law (exact)
- P03 Two-way coupling in a particle-laden channel (exact momentum balance)
- P04 Wall erosion of a pipe elbow (Finnie model; published elbow data, confirm)
- P05 Cyclone separator (Hoekstra 1999 or Stairmand data, confirm)

**Level 15 · Cryogenics** (real-gas properties from NIST, as cited data)
- P01 Liquid-nitrogen pipe chilldown, film-boiling heat flux (published correlation, confirm)
- P02 Cryogenic tank self-pressurisation and boil-off (NASA test data, confirm)
- P03 Cavitating liquid-nitrogen flow over a hydrofoil (Hord 1973, confirm)

**Level 16 · HVAC and indoor air**
- P01 Ventilated room (Nielsen IEA Annex 20 data, confirm)
- P02 Tall differentially heated cavity (Betts & Bokhari 2000, confirm)
- P03 Thermal comfort PMV/PPD and age of air in a room (ISO 7730 formula, exact post-processing)

About 40 problems in all. Each keeps the usual format: question, answer key, Fluent steps linked to the Fluent 2025 R2 User's Guide, OpenFOAM ESI and Foundation cases, real-data figures.

## 3. Build order when started
Batches of 3–5 problems, exact-answer problems first (L9-P01–P03, L12-P01, L13-P01/P03/P04, L14-P01/P02, L8-P01/P03), one build and check per batch. Rows marked (confirm) wait until their source is opened; anything unreachable is skipped and logged.

## 4. What the first batch taught (for later batches)
- Cloud OpenFOAM: ESI v2412 from conda-forge (`/opt/mm/ofenv.sh`) and Foundation v13 from dl.openfoam.org apt, as before.
- A choked nozzle traps start-up sound waves between the inlet and the throat in an inviscid explicit solver; average over a few flow-through times (`fieldAverage`).
- OpenFOAM porosity sources give a first-order error at a step in resistance (velocity wiggles at the zone faces); always run a mesh study of the pressure drop.
- Non-trivial initial fields (mode shapes, exact 1D fields) are written by a small Python script inside the case, so the same case runs on both forks.
