---
type: problem
id: L3-P06
title: Transient conduction in a slab
level: 3
domain: [solid, heat]
physics: [conduction, transient, solid zone]
competencies: [C5, C6]
topics: [solid-only energy case, thermal diffusivity, Fourier number, Biot number, Fourier series solution, time-step study, wall heat flux, cell zone type]
time: 1.5 h
difficulty: 1
tracks: [C, S]
source: {name: "Exact Fourier-series solution for a plane wall with suddenly changed surface temperature, derived on the Solution tab and computed by tools/batch3_exact.py"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: pass, foundation: pass, results: 0}
notes:
  answer: "Exact solution derived on the page (script included)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "laplacianFoam mesh and time-step studies on ESI v2606rc2 (owner's laptop, 2026-12-11): all graded values inside the pass bands on the reference settings."
  foundation: "Same runs on Foundation v14 (owner's laptop, 2026-12-11): identical to ESI to every printed digit."
fluent_student_ok: true
added: 2026-12-11
downloads:
  - {file: L3P06_fluent_meshes.zip, label: "Slab strip 0.01 × 0.1 m, 2 × 40 and 2 × 80 cells; zones bottom, top (faces), sides", tracks: [C, S], type: Fluent .msh}
  - {file: L3P06_openfoam_ESI.zip, label: "Slab case, openfoam.com syntax (laplacianFoam)", tracks: [C, S], type: OpenFOAM case}
  - {file: L3P06_openfoam_Foundation.zip, label: "The same case in openfoam.org syntax (foamRun functions + scalarTransport)", tracks: [C, S], type: OpenFOAM case}
  - {file: L3P06_reference_data.zip, label: "Exact values, run results, the exact-solution and plotting scripts", tracks: [all], type: CSV / Python}
check:
  - {key: Tc_100, label: "Centre temperature at t = 100 s (K)"}
  - {key: Tc_250, label: "Centre temperature at t = 250 s (K)"}
  - {key: t_390, label: "Time for the centre to reach 390 K (s)"}
related: [L3-P01, L3-P03, L1-P05]
---

<div class="q-grid">
<div>

**Problem.** A steel plate 100 mm thick, uniformly at 300 K, has both faces suddenly brought to 400 K (for example by condensing steam) and held there. Heat conducts inwards. How long until the middle of the plate is within 10 K of the faces?

This problem has **no flow at all**: only the energy equation in a solid. Setting up a solid-only case, and checking a transient conduction answer, are the skills.

## Given data

| Item | Value | Unit |
|---|---|---|
| Thickness 2L | 0.1 (faces at y = 0 and y = 0.1 m) | m |
| Conductivity k | 16 | W/(m·K) |
| Density ρ | 8000 | kg/m³ |
| Specific heat c<sub>p</sub> | 200 | J/(kg·K) |
| Thermal diffusivity α = k/(ρc<sub>p</sub>) | 1 × 10⁻⁵ | m²/s |
| Initial temperature | 300 everywhere | K |
| Faces, from t = 0 | 400 | K |
| Simulated time | 0 to 1000 s | s |

The plate is wide, so conduction is one-dimensional, across the thickness. Model a thin strip with insulated sides.

## Deliverables

1. Temperature profiles across the plate at t = 25, 100, 250 and 500 s.
2. The centre temperature at t = 50, 100 and 250 s.
3. The time at which the centre reaches 390 K.
4. The heat flux into the plate through one face at t = 100 s.
5. A time-step study with first- and second-order time schemes.

## Post-processing exercises

The codes in brackets point to the [post-processing map](../../methods/post-processing/).

1. **PP1 · Profiles at several saved times** (F45).
2. **PP2 · Centre temperature history** (F17, F40). A point monitor at the centre, every time step.
3. **PP3 · Wall heat flux** (F33). Total heat transfer rate through one face at t = 100 s, then divide by the face area.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Centre temperature at 100 and 250 s:** within 0.5 K. Why: a second-order time scheme with a 2.5 s step gets within 0.02 K, and first-order Euler needs Δt of about 1.25 s or less (0.28 K). A wrong property (k in place of α), a missed solid zone or a large first-order step fails.
- **Time to 390 K:** within 2 %.

</div>

<p class="muted" style="font-size:13px">With fixed face temperatures the Biot number is infinite. A face cooled by a fluid with finite h gives a different eigenvalue equation, λ tan λ = Bi, and the same method.</p>

</div>
</div>
