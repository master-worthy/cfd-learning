---
type: problem
id: L3-P02
title: Natural convection in a heated square cavity
level: 3
domain: [fluid, thermal]
physics: [laminar, buoyancy, Boussinesq, steady, incompressible, heat transfer]
competencies: [C4, C5, C7]
topics: [Rayleigh number, Prandtl number, Boussinesq approximation, gravity, Nusselt number, p_rgh, operating density, mesh study, benchmark comparison]
time: 3-4 h
difficulty: 2
tracks: [C, S]
source: {name: "Reference Nu (extrapolated): M. Hortmann, M. Perić, G. Scheurer (1990) and G. de Vahl Davis (1983), as quoted in T. Gjesdal, C. E. Wasberg, Ø. Andreassen, “Spectral element simulations of buoyancy-driven flow”, arXiv:physics/0305049, Table 1", url: "https://arxiv.org/abs/physics/0305049"}
badges: {answer: amber, fluent_paths: pending, fluent_script: pending, esi: amber, foundation: pass, results: 0}
notes:
  answer: "Mean Nu at Ra = 10⁴–10⁶ from Table 1 of an opened open-access paper that quotes the original benchmarks; the original 1983 and 1990 papers were not opened. Velocity maxima are not graded (no opened source)."
  fluent_paths: "Rows marked 'check' wait for confirmation on the owner's screen."
  fluent_script: "Fluent batch run on the owner's PC pending."
  esi: "Ra = 10³–10⁶ on 40², 80² and 160² meshes run with OpenFOAM ESI v2412 (cloud, 2026-12-09). Re-run on ESI v2606rc2 on the owner's laptop (2026-12-09) gives the same results as v2412."
  foundation: "Steady fluid-module cases (Boussinesq, scaled properties) run with Foundation OpenFOAM v13 (cloud, 2026-12-09) on three meshes for all four Ra: Nu within 0.02 % of ESI."
fluent_student_ok: true
added: 2026-12-09
downloads:
  - {file: L3P02_fluent_meshes.zip, label: "Unit-square cavity meshes 40×40 and 80×80; zones hot (x = 0), cold (x = 1), adiabatic (top and bottom)", tracks: [C, S], type: Fluent .msh}
  - {file: L3P02_openfoam_ESI.zip, label: "Cavity cases for Ra = 10³, 10⁴, 10⁵, 10⁶, openfoam.com syntax (buoyantBoussinesqSimpleFoam, laminar)", tracks: [C, S], type: OpenFOAM case}
  - {file: L3P02_openfoam_Foundation.zip, label: "The same four cases in openfoam.org syntax (foamRun fluid module, Boussinesq, steady)", tracks: [C, S], type: OpenFOAM case, note: "run on v13"}
  - {file: L3P02_reference_data.zip, label: "Reference Nu, run results on three meshes, GCI table and script", tracks: [all], type: CSV / Python}
check:
  - {key: nu_ra1e4, label: "Mean Nu on the hot wall, Ra = 10⁴"}
  - {key: nu_ra1e5, label: "Mean Nu on the hot wall, Ra = 10⁵"}
  - {key: nu_ra1e6, label: "Mean Nu on the hot wall, Ra = 10⁶"}
related: [L1-P01, methods/gci]
---

<div class="q-grid">
<div>

**Problem.** A square box of air is heated on one side and cooled on the other; the top and bottom are insulated. Warm fluid rises along the hot wall, crosses the top, sinks along the cold wall and returns along the bottom. Nothing drives the flow except buoyancy. This is the classic test of whether a code couples the energy equation to the momentum equation correctly, and it has been computed to four significant figures by several independent groups.

Compute the steady flow at four Rayleigh numbers and report how much heat crosses the box, as a mean Nusselt number.

![Square cavity: left wall hot, right wall cold, top and bottom adiabatic, gravity downwards](./fig/l3p02-schematic.svg)

## Given data

| Item | Value | Unit |
|---|---|---|
| Cavity side L (square, 2D) | 1 | m |
| Hot wall (x = 0) temperature T_h | T_c + ΔT | K |
| Cold wall (x = L) temperature T_c | your choice | K |
| Top and bottom walls | adiabatic, no slip | – |
| Prandtl number Pr = ν/α | 0.71 | – |
| Rayleigh number Ra = gβΔT L³/(να) | 10³, 10⁴, 10⁵, 10⁶ | – |
| Gravity | −y direction | – |
| Density model | Boussinesq (density varies only in the buoyancy term) | – |

Only Ra and Pr matter. Choose any consistent fluid properties, ΔT and g that give these values, and say which you chose. Nu is the heat flux through the hot wall divided by the conduction-only flux k ΔT / L, averaged over the wall.

## Deliverables

1. The mean Nusselt number on the hot wall (and the cold wall, as a check) at each Ra.
2. A 3-mesh study at each Ra, with the observed order and GCI for Nu.
3. Temperature contours and streamlines at each Ra.
4. The maximum horizontal velocity on the vertical centreline x = L/2 and the maximum vertical velocity on the horizontal centreline y = L/2, in units of α/L, with their positions.

## Post-processing exercises

Do these once your run has converged. The codes in brackets point to the [post-processing map](../../methods/post-processing/). How to do each one, in Fluent and in OpenFOAM, and what you should see, is at the end of the Solution tab.

1. **PP1 · Isotherms with velocity vectors on top** (F36). Show temperature contours and velocity vectors in one picture.
2. **PP2 · Streamlines** (F06). Line contours of the stream function at each Ra.
3. **PP3 · Mean Nusselt number on the hot wall** (F33, F15). Report the average wall heat flux on the hot and cold walls and turn it into Nu.
4. **PP4 · Velocity maxima in α/L units** (F02, F22). Plot u along x = L/2 and v along y = L/2 in units of α/L and read the maxima and their positions.

**Extra practice (optional).** Not needed here, but these practise skills used in other problems.

- **E1 · Local Nu along the hot wall** (F02). Plot the local Nusselt number along the hot wall.
- **E2 · Save a scene as a picture** (F10). Save the contours-plus-vectors picture as a PNG for each Ra.

</div>
<div class="q-aside">

<div class="passbox">

### Pass criteria

- **Nu at Ra = 10⁴ and 10⁵:** within 2 % of the extrapolated benchmark value. Why: at these Ra a uniform mesh of 80×80 cells gets within 1 %; 2 % catches a wrong Ra, a wrong Pr or a missing buoyancy term, which give errors of 10 % or more.
- **Nu at Ra = 10⁶:** within 3 %. Why: the wall boundary layers are thin and a uniform mesh converges more slowly.
- **Hot and cold wall Nu** agree to 0.1 % or better (the energy balance of a converged steady run).
- **Ra = 10³** and the velocity maxima: reported and compared between meshes, not graded.

</div>

<p class="muted" style="font-size:13px">Scaling hint: with α = 1 m²/s and L = 1 m, velocities come out directly in units of α/L, the units the benchmark papers use.</p>

</div>
</div>
