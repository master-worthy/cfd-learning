# 09 · Problem-set expansion and micro-drills plan

Asked by the owner on 2026-12-10: "expand the problem set, first more problems, second ways to demonstrate or practise even tinier stuff that takes a learner from about 50/100 confidence to much higher." Logged as DECISIONS 80. Level 7 (dynamic meshes) is planned separately in `08-dynamic-mesh-plan.md` and is not touched here.

## Part A · Micro-drills

### What a drill is

A drill trains **one** small skill in 2 to 10 minutes: one setting, one boundary condition, one solver control, one meshing action, one report, or one classic mistake. A full problem asks "can you solve this flow?"; a drill asks "do you know exactly what this one field does, and can you do it without looking?".

Two kinds:

| Kind | Learner does | Checked by |
|---|---|---|
| **Practise** (P) | Makes one change on a tiny supplied case (or answers from the dictionary/panel), predicts the effect, then checks | The hidden **Check** block: expected value, what you should see, why |
| **Demo** (D) | Reads a before/after of one setting flipped on a real run, predicts first | Same hidden block; figures only from real runs (rule 3 of HANDOFF), otherwise "figure pending run" |

Every drill has the same five parts, in this order:

1. **Header line**: ID, title, kind, time.
2. **Why it matters**: one or two sentences, the confidence gap it closes.
3. **Do**: numbered steps on a named supplied case (existing downloads are reused: L1-P01 `cavity_32x32.msh`, L1-P02 channel meshes, the OpenFOAM `cavity_Re100` and `poiseuille` cases), or a question about a panel/dictionary.
4. **Predict**: one question answered before opening the check.
5. **Check** (collapsed): the answer, what you should see, the usual wrong answer and why, and the help link.

Fluent labels follow the site rule: a label is **help ✓** only when it appears on the linked Fluent 2025 R2 User's Guide page (`tools/fluent_help_check.py` method); otherwise it is marked **check** (confirm on screen). OpenFOAM keywords are given for ESI and Foundation where they differ.

### IDs and placement

- ID: `D-<software>-<topic>-<nn>`; software `FL` (Fluent), `OF` (OpenFOAM, both forks), `GN` (general, software-neutral). Example `D-FL-BC-03`.
- Pages: `src/content/learn/drills/` in the existing `pages` collection (no schema, layout or component changes). One page per drill set, 5 to 10 drills per page; `learn/drills/index.md` lists the sets with a "confidence ladder" (which sets to do before which level).
- Each full problem can later link "drills for this problem" (the problem pages are not changed in batch 1, to stay clear of the redesign thread).

### Drill sets (first build, about 90 drills)

Fluent (FL): mesh import and checks (MESH) · General and operating conditions (GEN) · materials (MAT) · inlets and outlets (BC) · walls (WALL) · turbulence inputs at boundaries (TURB) · solution methods (METH) · controls and relaxation (CTRL) · initialisation (INIT) · residuals, reports and convergence (CONV) · transient settings (TRAN) · post-processing quick skills (POST, links into the existing post-processing map rather than repeating it).

OpenFOAM (OF): case structure and dictionaries (CASE) · blockMesh (BLOCK) · checkMesh and mesh quality (CHECK) · boundary condition types (BC) · fvSchemes (SCH) · fvSolution, solvers and algorithms (SOL) · controlDict and function objects (CTRL) · running, logs and restarts (RUN) · post-processing utilities (POST) · ESI vs Foundation differences (FORK).

General (GN): units and dimensional checks, Reynolds/y⁺/Courant hand estimates, reading a residual plot, mesh-independence and GCI in three numbers.

### Confidence ladder

Each set page ends with a self-test list ("can you do every one of these without this page?"). The drills index maps sets to levels: before Level 1 → GEN, BC, WALL, METH, INIT, CONV, CASE, BLOCK, OF-BC; before Level 2 → TURB, y⁺ estimate, wall-function choices; before Level 4 → TRAN, Courant; and so on.

## Part B · More full problems

The plan has 30 slots (26 + 4 CERT); 21 are written. The rest are blocked (NASA TMR certificate, L3-P04 data). New problems are added with **exact answers** so they need no blocked source, and each teaches a skill the current set misses:

| ID | Problem | Exact answer | New skill |
|---|---|---|---|
| L1-P05 | Impulsively started plate (Stokes' first problem) | erfc similarity solution | First transient run; time-step and mesh convergence of a transient |
| L1-P06 | Oscillating plate (Stokes' second problem) | Exponentially damped wave | Periodic steady state; how many cycles to wash out the start |
| L3-P06 | Transient conduction in a slab | Fourier series | Solid-only energy case; Biot/Fourier numbers; time-step study |
| L3-P07 | Couette flow with viscous heating | Brinkman-number profile | Viscous heating switch; thermal wall BCs |
| L4-P06 | Pulsatile channel flow (Womersley) | Womersley solution | Time-varying pressure gradient or inlet; phase-resolved post-processing |

Runs: no OpenFOAM in the cloud session, so cases are generated by `tools/make_<id>_cases.py` and run on the owner's laptop WSL (ESI v2606rc2, nice 19) through a Remote Control session, as the Level 1 v2606 runs were. Pages without run data say "figure pending run".

## Batches

1. This plan; drill index; Fluent BC, WALL, GEN, METH, INIT, CONV; OpenFOAM BC, SCH, SOL, CTRL. One build + check-data + check-links, then push.
2. Remaining drill sets.
3. L1-P05 and L3-P06 (cases, laptop runs, pages).
4. L1-P06, L3-P07, L4-P06.
