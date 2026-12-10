---
title: Post-processing map
description: Every post-processing skill the problems practise, in Fluent and OpenFOAM, and which problem teaches it first.
order: 7
topics: [post-processing, fluent, openfoam]
---

Each problem ends with **post-processing exercises** on its Question tab, with "how to and what you should see" on its Solution tab. Together they cover the post-processing you will meet across the whole course. Each skill is taught properly once, in the problem listed first, and then comes back where it is needed. Items marked **E** on a problem page are optional extra practice: they go beyond that problem but train a skill used later.

Problems marked "planned" are not written yet; their skills are taught where they first appear in a written problem until then.

## Fluent

| Code | Skill | First practised in | Practised again in |
|---|---|---|---|
| F01 | Line and rake surfaces for report lines | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/), [L1-P04](../../practice/l1-p04/), [L2-P02](../../practice/l2-p02/) |
| F02 | XY plot of a field along a line or boundary | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/), [L1-P03](../../practice/l1-p03/), L2-P05 (planned), [L3-P01](../../practice/l3-p01/) |
| F03 | Overlay reference data from a .xy file | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/), [L1-P03](../../practice/l1-p03/), [L2-P02](../../practice/l2-p02/), [L3-P02](../../practice/l3-p02/) |
| F04 | Write plot data to file; compare meshes on one plot | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/), L2-P01 (planned) |
| F05 | Filled contours, levels, manual range and Clip to Range | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/), [L1-P04](../../practice/l1-p04/), [L3-P02](../../practice/l3-p02/), [L4-P03](../../practice/l4-p03/) |
| F06 | Line contours of stream function (streamlines in 2D) | [L1-P01](../../practice/l1-p01/) | [L3-P02](../../practice/l3-p02/) |
| F07 | Velocity vectors: scale, skip, colour | [L1-P01](../../practice/l1-p01/) | [L1-P04](../../practice/l1-p04/), [L3-P02](../../practice/l3-p02/) |
| F08 | Report definitions, report plots and report files during the run | [L1-P01](../../practice/l1-p01/) | L2-P04 (planned), [L4-P01](../../practice/l4-p01/) |
| F09 | Surface integrals: facet minimum, maximum, average | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/) |
| F10 | Save picture (PNG) for a report | [L1-P01](../../practice/l1-p01/) | CERT-1 (planned) |
| F11 | Export solution data on surfaces (ASCII/CSV) | [L1-P01](../../practice/l1-p01/) | [L1-P04](../../practice/l1-p04/), [L2-P02](../../practice/l2-p02/) |
| F12 | Mesh display, zone colours and edges | [L1-P02](../../practice/l1-p02/) | [L1-P04](../../practice/l1-p04/), [L3-P03](../../practice/l3-p03/) |
| F13 | Fluxes report: mass balance | [L1-P02](../../practice/l1-p02/) | [L1-P03](../../practice/l1-p03/), [L3-P01](../../practice/l3-p01/), [L6-P02](../../practice/l6-p02/) |
| F14 | Several surfaces on one XY plot (profile development) | [L1-P02](../../practice/l1-p02/) | L2-P05 (planned), [L6-P03](../../practice/l6-p03/) |
| F15 | Area-weighted average of wall quantities | [L1-P02](../../practice/l1-p02/) | [L1-P03](../../practice/l1-p03/), [L3-P01](../../practice/l3-p01/) |
| F16 | Periodic flow: computed pressure gradient and periodic pressure | [L1-P02](../../practice/l1-p02/) | [L2-P02](../../practice/l2-p02/) |
| F17 | Probe point values | [L1-P01](../../practice/l1-p01/) | [L4-P01](../../practice/l4-p01/) |
| F18 | Iso-surfaces (constant x, constant value) | [L1-P03](../../practice/l1-p03/) | [L3-P01](../../practice/l3-p01/), [L5-P01](../../practice/l5-p01/) |
| F19 | Iso-clip: part of a surface | [L1-P03](../../practice/l1-p03/) | L2-P05 (planned) |
| F20 | Axisymmetric cases: mirror view, axis plots, how reports integrate | [L1-P03](../../practice/l1-p03/) | [L3-P01](../../practice/l3-p01/) |
| F21 | Force reports | [L1-P03](../../practice/l1-p03/) | L2-P04 (planned), [L4-P01](../../practice/l4-p01/) |
| F22 | Custom field functions | [L1-P04](../../practice/l1-p04/) | [L1-P03](../../practice/l1-p03/), [L2-P02](../../practice/l2-p02/), [L3-P01](../../practice/l3-p01/), [L4-P03](../../practice/l4-p03/) |
| F23 | XY plot against a custom x-axis (similarity variables) | [L1-P04](../../practice/l1-p04/) | [L2-P02](../../practice/l2-p02/) |
| F24 | Skin-friction coefficient and Reference Values | [L1-P04](../../practice/l1-p04/) | L2-P01 (planned), L2-P03 (planned) |
| F25 | Line integrals (Integral on a line): δ*, θ, flow rates | [L1-P04](../../practice/l1-p04/) | L2-P01 (planned) |
| F26 | Zoom, save and restore views | [L1-P04](../../practice/l1-p04/) | L2-P04 (planned) |
| F27 | y⁺ along a wall | L2-P01 (planned) | [L2-P02](../../practice/l2-p02/), L2-P05 (planned) |
| F28 | Turbulence fields: k, ε/ω, turbulent viscosity ratio | [L2-P02](../../practice/l2-p02/) | L2-P05 (planned) |
| F29 | Log-axis XY plots (u⁺ against y⁺) | [L2-P02](../../practice/l2-p02/) | L2-P01 (planned) |
| F30 | Pressure coefficient along a wall | L2-P03 (planned) | L2-P04 (planned) |
| F31 | Lift and drag coefficients, one run per case in a sweep | L2-P04 (planned) | [L4-P01](../../practice/l4-p01/) |
| F32 | Reattachment point from the sign change of wall shear | L2-P05 (planned) | – |
| F33 | Temperature contours, wall heat flux, total heat transfer rate (energy balance) | [L3-P01](../../practice/l3-p01/) | [L3-P02](../../practice/l3-p02/), [L3-P03](../../practice/l3-p03/) |
| F34 | Pathlines | L2-P05 (planned) | [L1-P02](../../practice/l1-p02/), [L1-P04](../../practice/l1-p04/), L3-P04 (planned) |
| F35 | Mass-weighted average (bulk temperature) and Nusselt number | [L3-P01](../../practice/l3-p01/) | L3-P04 (planned) |
| F36 | Contours with vectors on top (overlays, scenes) | [L3-P02](../../practice/l3-p02/) | [L6-P02](../../practice/l6-p02/) |
| F37 | Conjugate heat transfer: solid-zone contours, interface plots | [L3-P03](../../practice/l3-p03/) | – |
| F38 | Radiation quantities and radiation heat flux reports | [L3-P05](../../practice/l3-p05/) | – |
| F39 | Local Nusselt number along a wall against r/D | L3-P04 (planned) | – |
| F40 | Transient monitors and report files over time | [L4-P01](../../practice/l4-p01/) | [L4-P02](../../practice/l4-p02/), [L5-P01](../../practice/l5-p01/) |
| F41 | FFT of a monitor (Strouhal number) | [L4-P01](../../practice/l4-p01/) | – |
| F42 | Data sampling for time statistics (mean, RMS) | [L4-P01](../../practice/l4-p01/) | [L6-P02](../../practice/l6-p02/) |
| F43 | Solution animations | [L4-P01](../../practice/l4-p01/) | [L5-P01](../../practice/l5-p01/), [L5-P02](../../practice/l5-p02/) |
| F44 | Mach number and numerical schlieren (density gradient) | [L4-P03](../../practice/l4-p03/) | [L4-P02](../../practice/l4-p02/) |
| F45 | Plots at several saved time steps | [L4-P02](../../practice/l4-p02/) | [L5-P01](../../practice/l5-p01/) |
| F46 | Moment and torque reports | [L4-P04](../../practice/l4-p04/) | [L4-P05](../../practice/l4-p05/) |
| F47 | Cylindrical velocity components (tangential velocity) | [L4-P04](../../practice/l4-p04/) | [L4-P05](../../practice/l4-p05/) |
| F48 | Moving-mesh display | [L4-P05](../../practice/l4-p05/) | – |
| F49 | Volume fraction contours and the 0.5 interface | [L5-P01](../../practice/l5-p01/) | [L5-P02](../../practice/l5-p02/) |
| F50 | Front position or interface height from a report | [L5-P01](../../practice/l5-p01/) | – |
| F51 | Volume integrals: bubble volume, centroid | [L5-P02](../../practice/l5-p02/) | [L1-P03](../../practice/l1-p03/) |
| F52 | Particle tracks and the DPM summary | [L5-P03](../../practice/l5-p03/) | – |
| F53 | Phase-specific fields and bed height | [L5-P04](../../practice/l5-p04/) | – |
| F54 | Species mass fraction contours and profiles | [L6-P01](../../practice/l6-p01/) | [L6-P02](../../practice/l6-p02/), [L6-P03](../../practice/l6-p03/) |
| F55 | Mixing: uniformity index and standard deviation | [L6-P02](../../practice/l6-p02/) | – |
| F56 | Jet centreline decay and half-width | [L6-P03](../../practice/l6-p03/) | – |
| F57 | Histogram of a field | [L6-P02](../../practice/l6-p02/) | [L1-P01](../../practice/l1-p01/), [L1-P02](../../practice/l1-p02/) |
| F58 | Batch post-processing from a journal (TUI), automatic export | CERT-1 (planned) | CERT-2 (planned), CERT-3 (planned), CERT-4 (planned) |

## OpenFOAM (ParaView and command line)

On OpenFOAM Foundation the post-processing utility is `foamPostProcess`; on ESI (openfoam.com) it is `postProcess`. Function object names and options differ in places between the two; each problem gives both.

| Code | Skill | First practised in | Practised again in |
|---|---|---|---|
| O01 | Sample along lines (sample / sets function object) | [L1-P01](../../practice/l1-p01/) | [L1-P02](../../practice/l1-p02/), [L1-P04](../../practice/l1-p04/), [L2-P02](../../practice/l2-p02/) |
| O02 | Residual history from the log (foamLog) and plotting it | [L1-P01](../../practice/l1-p01/) | [L2-P02](../../practice/l2-p02/) |
| O03 | ParaView: open case.foam, Plot Over Line, overlay reference CSV | [L1-P01](../../practice/l1-p01/) | [L1-P03](../../practice/l1-p03/), [L1-P04](../../practice/l1-p04/) |
| O04 | ParaView: colour by field, colour-map range, rescale | [L1-P01](../../practice/l1-p01/) | [L3-P02](../../practice/l3-p02/) |
| O05 | ParaView: Stream Tracer and Glyph (vectors) | [L1-P01](../../practice/l1-p01/) | [L4-P01](../../practice/l4-p01/) |
| O06 | streamFunction function object | [L1-P01](../../practice/l1-p01/) | – |
| O07 | ParaView: save screenshots and animations | [L1-P01](../../practice/l1-p01/) | [L4-P01](../../practice/l4-p01/), [L5-P01](../../practice/l5-p01/) |
| O08 | checkMesh and the patch list; mesh display in ParaView | [L1-P02](../../practice/l1-p02/) | [L1-P03](../../practice/l1-p03/) |
| O09 | wallShearStress function object | [L1-P02](../../practice/l1-p02/) | [L1-P03](../../practice/l1-p03/), [L1-P04](../../practice/l1-p04/) |
| O10 | surfaceFieldValue: area averages, mass balance with sum(phi) | [L1-P02](../../practice/l1-p02/) | [L1-P03](../../practice/l1-p03/), [L3-P01](../../practice/l3-p01/) |
| O11 | Function objects during the run vs postProcess after it | [L1-P02](../../practice/l1-p02/) | [L4-P01](../../practice/l4-p01/) |
| O12 | ParaView: Reflect and Rotational Extrusion (axisymmetric) | [L1-P03](../../practice/l1-p03/) | – |
| O13 | ParaView: Slice and Clip | [L1-P03](../../practice/l1-p03/) | [L3-P03](../../practice/l3-p03/) |
| O14 | Python: read postProcessing/ output for a mesh study | [L1-P02](../../practice/l1-p02/) | [L1-P04](../../practice/l1-p04/) |
| O15 | ParaView: Calculator (custom fields) | [L1-P04](../../practice/l1-p04/) | [L2-P02](../../practice/l2-p02/) |
| O16 | ParaView: Integrate Variables (δ*, θ, flow rates) | [L1-P04](../../practice/l1-p04/) | – |
| O17 | yPlus function object | L2-P01 (planned) | [L2-P02](../../practice/l2-p02/) |
| O18 | forces and forceCoeffs function objects | L2-P04 (planned) | [L4-P01](../../practice/l4-p01/), [L4-P04](../../practice/l4-p04/) |
| O19 | probes function object | [L4-P01](../../practice/l4-p01/) | [L4-P02](../../practice/l4-p02/) |
| O20 | fieldAverage (mean and fluctuations) | [L4-P01](../../practice/l4-p01/) | [L2-P02](../../practice/l2-p02/) |
| O21 | vorticity and Q function objects | [L4-P01](../../practice/l4-p01/) | – |
| O22 | MachNo function object | [L4-P02](../../practice/l4-p02/) | [L4-P03](../../practice/l4-p03/) |
| O23 | wallHeatFlux function object | [L3-P01](../../practice/l3-p01/) | [L3-P02](../../practice/l3-p02/) |
| O24 | volFieldValue: volume integrals | [L5-P01](../../practice/l5-p01/) | [L5-P02](../../practice/l5-p02/) |
| O25 | ParaView: Contour filter (iso-surfaces, alpha = 0.5) | [L5-P01](../../practice/l5-p01/) | [L5-P02](../../practice/l5-p02/) |
| O26 | ParaView: Plot Data Over Time | [L4-P02](../../practice/l4-p02/) | [L4-P01](../../practice/l4-p01/) |
| O27 | Lagrangian particles in ParaView | [L5-P03](../../practice/l5-p03/) | – |
| O28 | CourantNo function object | [L5-P01](../../practice/l5-p01/) | [L4-P01](../../practice/l4-p01/) |
| O29 | Multi-region display (conjugate heat transfer) | [L3-P03](../../practice/l3-p03/) | – |
| O30 | foamToVTK export | [L6-P02](../../practice/l6-p02/) | – |
| O31 | Python FFT of a force history (Strouhal number) | [L4-P01](../../practice/l4-p01/) | – |
| O32 | pvpython batch script for figures | CERT-1 (planned) | CERT-2 (planned) |
