# 03 · Competency map (C1–C12)

Definitions are taken verbatim from the P01 pilot PDF ("Competency map (used to tag every problem)", page 4). The original plan names C1–C12 but does not define them; the pilot does. Each code means: "You can decide / do without help".

| Code | Area | You can decide / do without help |
|---|---|---|
| C1 | Problem framing | Steady vs transient; 2D, axisymmetric or 3D; symmetry and periodicity; domain extent |
| C2 | Geometry prep | Fluid volume, named selections, 2D plane requirements |
| C3 | Meshing | Element type, sizing, inflation for target y⁺, quality metrics |
| C4 | Physics models | Laminar/turbulent, model choice, energy, buoyancy, compressibility |
| C5 | Materials | Constant vs variable properties, ideal gas, mixtures |
| C6 | Boundary conditions | Inlets, outlets, walls (moving, thermal), symmetry, periodic, reference pressure |
| C7 | Cell zones | Porous, MRF/sliding, solids, sources |
| C8 | Solver settings | Coupling, discretisation, pseudo-time / time step, relaxation |
| C9 | Convergence | Residuals, monitors, imbalance; converged vs stalled |
| C10 | Verification | Mesh / time-step independence, Richardson extrapolation, GCI |
| C11 | Validation & post | Comparison with data, lines, XY plots, contours, export |
| C12 | Workflow | Expressions, journals, parametric runs, troubleshooting |

Note: PLAN.md's level headings (e.g. "Level 3 · Heat transfer (C4, C5, C7)") use these codes; check they still fit once each level is written.

Level headings as written in PLAN.md:
- Level 1 · Core workflow (C1–C3, C6, C9, C11)
- Level 2 · Turbulence and walls (C4, C8, C10)
- Level 3 · Heat transfer (C4, C5, C7)
- Level 4 · Transient, compressible, moving (C7, C8)
- Level 5 · Multiphase (C4–C8)
- Level 6 · Species transport (C4, C5)

L1-P01 metadata: `competencies: [C1, C3, C4, C6, C8, C9, C10, C11]`
