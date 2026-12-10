---
type: problem
id: L2-P02
title: Turbulent channel, Reτ = 395
level: 2
domain: [fluid]
physics: [turbulent, RANS, steady, incompressible]
competencies: [C4, C8, C10]
topics: [wall units, y+, wall functions, low-Re wall treatment, k-omega SST, k-epsilon, DNS comparison, periodic boundary]
time: 3-4 h
difficulty: 2
tracks: [C, S]
source: {name: "R. D. Moser, J. Kim, N. N. Mansour, “DNS of Turbulent Channel Flow up to Re_tau=590” (cited in the data file header as to appear in Physics of Fluids); data files chan395.means and chan395.reystress from the AGARD-AR-345 database", url: "https://torroja.dmt.upm.es/turbdata/agard/chapter5/PCH10/chan395/profiles/"}
badges: {answer: pass, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Reference values computed directly from the DNS data files (downloaded 2026-12-09)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "k-ω SST (3 meshes) and k-ε with wall functions (3 meshes) run with OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Run with Foundation OpenFOAM v14 on the owner's laptop (2026-12-09): SST pressure gradient 1.00548 against ESI 1.00548, u_τ 1.0027 in both."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L2P02_fluent_meshes.zip, label: "Half-channel meshes 0.1 × 1 m: wall-resolved 4×80 (graded 60) and wall-function 4×6; zones inlet/outlet (make periodic), wall, top (symmetry)", tracks: [C, S], type: Fluent .msh}
  - {file: L2P02_openfoam_ESI.zip, label: "Periodic half-channel cases, openfoam.com syntax: k-ω SST (wall-resolved) and k-ε (wall functions)", tracks: [C, S], type: OpenFOAM case}
  - {file: L2P02_openfoam_Foundation.zip, label: "The same cases in openfoam.org syntax (foamRun)", tracks: [C, S], type: OpenFOAM case, note: "run on v14"}
  - {file: L2P02_reference_data.zip, label: "DNS profiles (U+, Reynolds stresses, k+) as CSV and the original data files, run results, GCI script", tracks: [all], type: CSV / Python}
check:
  - {key: utau_ratio, label: "Your u_τ divided by the DNS u_τ (with the units below, simply your u_τ)"}
  - {key: cf_bulk, label: "Skin-friction coefficient Cf = τw / (½ρUb²)"}
related: [L1-P02, methods/gci]
---

<div class="q-grid">
<div>

**Problem.** Turbulent flow between two infinite parallel plates, fully developed, at a friction Reynolds number $\mathrm{Re}_\tau$ = $u_\tau$h/ν ≈ 395. This flow has been computed exactly, eddy by eddy, by direct numerical simulation (DNS). Your job is to predict it with steady RANS turbulence models, see where they agree with the DNS and where they do not, and learn what y+ and wall functions really mean.

Set up the case so that the DNS answer is easy to recognise: with the data below, the DNS friction velocity is exactly **$u_\tau$ = 1 m/s**. Whatever your model gives for $u_\tau$ is its error.

## Given data

| Item | Value | Unit |
|---|---|---|
| Channel half-height h (walls at y = 0 and y = 2h) | 1 | m |
| Density ρ | 1 | kg/m³ |
| Kinematic viscosity ν | 1/392.24 = 2.5495×10⁻³ | m²/s |
| Bulk (mean) velocity Ub | 17.5448, in +x | m/s |
| Bulk Reynolds number Ub·2h/ν | 13 764 | – |
| DNS friction Reynolds number $\mathrm{Re}_\tau$ | 392.24 | – |

Ub is the DNS bulk velocity in wall units, integrated from the DNS mean profile. Because the flow is symmetric, you may model half the channel (0 ≤ y ≤ h) with a symmetry plane at y = h, and a short periodic segment in x.

## Deliverables

1. $u_\tau$ and $C_f$ = $\tau_w$/(½ρUb²) from two approaches: a **wall-resolved** model (first cell at y+ below 1) and a **wall-function** model (first cell at y+ of about 30).
2. U+ = U/$u_\tau$ against y+ = yuτ/ν on a log axis, with the DNS profile, for both.
3. The turbulent kinetic energy k+ = k/$u_\tau$² against y+, with the DNS.
4. A 3-mesh study for the wall-resolved model, and a y+ sensitivity test (three first-cell heights) for the wall-function model.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · y⁺ of the first cell** (F27). Plot y⁺ along the wall for both meshes. Is the first cell where each model needs it?
2. **PP2 · u⁺ against y⁺ on a log axis** (F22, F23, F29). Make u⁺ and y⁺ as custom quantities, plot u⁺ against y⁺ with a logarithmic x-axis and overlay the DNS profile.
3. **PP3 · Turbulence fields** (F28). Contours of turbulent kinetic energy and of the turbulent viscosity ratio μt/μ. Then plot k⁺ against y⁺ with the DNS.
4. **PP4 · Wall shear and $C_f$ from reports** (F15, F24). Report the area-averaged wall shear stress, then $u_\tau$ and $C_f$ from it. Check your Reference Values first.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Export for your own log plot** (F11). Export the profile across the channel to CSV and make the u⁺–y⁺ plot in Python or a spreadsheet.
- **E2 · Histogram of y⁺** (F57). A histogram of y⁺ over the wall faces.

</div>
<div class="q-aside">

![Schematic of the Turbulent channel, Reτ = 395 problem: geometry, dimensions and boundary conditions from the Given data table.](./fig/l2p02-schematic.svg)

<p class="muted" style="font-size:13px;margin-top:-6px">Fig. L2-P02-1. Geometry and boundary conditions (drawn by tools/plot_schematics.py from the Given data; not to scale where noted).</p>

<div class="passbox">

### Pass criteria

- **$u_\tau$, wall-resolved model:** within 3 % of the DNS ($C_f$ within 6 %). Why: good RANS models are calibrated on flows like this one and should be close; the band covers model differences, not mistakes.
- **$u_\tau$, wall functions:** within 6 % ($C_f$ within 12 %). Why: the log law behind wall functions is an approximation at this low Re.
- **First-cell y+:** below 1 for the wall-resolved run, between 30 and 100 for the wall-function run, and reported.
- **k+:** reported and compared, not graded. RANS models are not expected to reproduce the near-wall peak.

</div>

<p class="muted" style="font-size:13px">Cf follows from uτ: Cf = 2(uτ/Ub)². Both are listed because Fluent reports Cf and OpenFOAM makes uτ easy.</p>

</div>
</div>
