---
title: Micro-drills
description: Two- to ten-minute drills on one setting, one boundary condition, one solver control or one classic mistake at a time, in Fluent and OpenFOAM.
order: 5
topics: [drills, fluent, openfoam]
---

A full problem asks *can you solve this flow?* A drill asks something smaller: **do you know exactly what this one field does, and can you set it without looking?** Most of the gap between "I can follow a tutorial" (about 50/100 confidence) and "I set up a new case and trust it" is made of these small things.

## How a drill works

Every drill has the same parts:

1. **Why it matters**: the confidence gap it closes.
2. **Do**: a short task on a tiny case you already have from the problem downloads (mostly the L1-P01 cavity and the L1-P02 channel), or a question about one panel or dictionary.
3. **Predict**: answer this *before* you open the check. Write it down. A wrong prediction you then correct is worth more than a right guess.
4. **Check** (hidden): the answer, what you should see, the usual wrong answer and why, and the help link.

There are two kinds. **Practise** drills you do yourself. **Demo** drills show one setting flipped on a real run; their figures appear once the run is done (the site never draws illustrative plots).

Fluent rows use the site's convention: **help ✓** means the label was found on the linked Fluent 2025 R2 User's Guide page; **check** means confirm the label on your own screen. OpenFOAM drills give ESI (openfoam.com) and Foundation (openfoam.org) syntax where they differ.

## The sets

| Set | Software | Drills | Do before |
|---|---|---|---|
| [Boundary condition types](openfoam/boundary-conditions/) | OpenFOAM | 10 | Level 1 |
| [fvSchemes](openfoam/fvschemes/) | OpenFOAM | 8 | Level 1 |
| [fvSolution: solvers and algorithms](openfoam/fvsolution/) | OpenFOAM | 7 | Level 1 |
| [controlDict and function objects](openfoam/controldict/) | OpenFOAM | 7 | Level 1, again before Level 4 |
| [blockMesh and checkMesh](openfoam/blockmesh-checkmesh/) | OpenFOAM | 7 | Level 1 |
| [Inlets and outlets](fluent/inlets-outlets/) | Fluent | 9 | Level 1 |
| [Walls](fluent/walls/) | Fluent | 7 | Level 1 |
| [General, models and operating conditions](fluent/general/) | Fluent | 6 | Level 1 |
| [Solution methods and controls](fluent/methods-controls/) | Fluent | 7 | Level 1 |
| [Initialisation, residuals and reports](fluent/init-convergence/) | Fluent | 7 | Level 1 |
| [Turbulence model and boundary inputs](fluent/turbulence-inputs/) | Fluent | 7 | Level 2 |
| [Transient settings](fluent/transient/) | Fluent | 6 | Level 4 |

More sets are planned: materials, Fluent meshing actions, running and restarting OpenFOAM, and the ESI vs Foundation differences.

## Using the drills to raise your confidence

- **First pass:** do every drill in a set in order, with the case open.
- **Second pass, a few days later:** read only the *Predict* line of each drill and answer it from memory. Open the check only to confirm.
- Each set ends with a **self-test**. When you can tick every line without the page, that skill is done; move on to the problems that use it.
