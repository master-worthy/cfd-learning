# 01 · Page template

Source: PLAN.md, sections "Content model", "Problem metadata", "UI and UX design" (question and solution page layout). The P01 pilot PDF is the content reference; its length stays.

**Implementation (2026-12-09):** components live in `src/components/` (MenuPath, SoftwareTabs + Tab, Collapse, TryFirst, DecisionTable, StepStrip, Figure, CsvTable, AnswerCheck, TrackPicker, Downloads, Badges). Headings `### F<n> · …` and `### O<n> · …` feed the step strip automatically. In MDX, avoid bare `{` `}` and `<` in prose (they are JSX); put them in code spans.

**Stack (DECISIONS.md #14):** Astro static site with a custom app-style UI, deployed to GitHub Pages. Content stays as Markdown/MDX with front matter; the app components (header band, badges, track picker, downloads, decision tables, step strip, answer check, progress) render it. Authors never write HTML.

Each problem = one content folder (what the author writes) plus its downloads:

```
src/content/problems/L<level>/P<nn>-<short-name>/
├─ index.md        question page (front matter + Markdown sections)
├─ answer-key.mdx  Answer key tab (front matter: problem, check values) (DECISIONS #21)
├─ solution.mdx    Solution tab (Markdown + the app components below)
├─ results/        one YAML file per practitioner result
├─ data/           reference CSVs, settings checklist YAML
└─ fig/            generated SVG/PNG
public/files/L<level>-P<nn>/   geometry, meshes, cases, scripts (zips), served as downloads
```

The page shell (header band, tabs Question · Answer key · Solution · Results, badges, track picker, downloads list, "Check your answer" box) comes from the front matter, so the Markdown holds only the words, tables and figures.

---

## Question page skeleton (`index.md`, one screen / one A4 sheet, NO answers)

The header band, badges, track picker and downloads are generated from front matter; the `downloads` list replaces a hand-written table.

```markdown
---
id: L1-P01
title: 2D lid-driven cavity, Re = 100 and 1000
level: 1
domain: [fluid]
physics: [laminar, steady, incompressible]
competencies: [C1, C3, C4, C6, C8, C9, C10, C11]
time: 3-5 h
difficulty: 1        # 1-5
tracks: [A, B, C, S]
source: {name: "Ghia et al. 1982", doi: "10.1016/0021-9991(82)90058-4"}
badges: {answer: pending, fluent_paths: pending, fluent_script: pending, esi: pending, foundation: pending, results: 0}
fluent_student_ok: true   # fits the 512K cell limit
downloads:
  - {file: geometry.step, label: Cavity geometry, tracks: [A, B]}
  - {file: mesh.msh, label: Fluent mesh, tracks: [C, S]}
  - {file: openfoam-case.zip, label: OpenFOAM case (ESI and Foundation), tracks: [C, S]}
  - {file: reference.csv, label: Reference data, tracks: [A, C]}
check:          # optional: fields for the "Check your answer" box; tolerance from the pass criteria
  - {key: Re1000_u_min, label: "<deliverable label>", tolerance: "<from pass criteria>"}
---

# <ID> · <Title>

<!-- Header band: ID, title, level, competency tags, time, difficulty, status badges (generated from front matter) -->

## Statement
<1–2 paragraphs: physical description, steady/transient, 2D/3D>

## Schematic
![<alt text describing the geometry and BCs>](fig/schematic.svg)
<!-- New SVG drawing: geometry, dimensions, boundary conditions, report lines -->

## Given data
| Item | Value | Unit |
|---|---|---|
| Geometry | | |
| Fluid properties | | |
| Operating conditions | | |
| Boundary conditions | | |

## Deliverables
1. ...
2. ...

## Pass criteria
| Quantity | Tolerance vs answer key | Reason for the band |
|---|---|---|

## Downloads
| File | Type | Size | Track | What it is for |
|---|---|---|---|---|
| Geometry | STEP/IGES | | A, B | |
| Mesh | Fluent .msh | | C, S | |
| Case | OpenFOAM case (zip) | | C, S | |
| Reference data | CSV / Fluent XY | | all | |
| Scripts | journal / PyFluent | | Script | |

## Choose a track
<!-- Track picker buttons A, B, C, S: what each starts from -->

## Source
<Citation>, DOI: <doi>, dataset: <link>

[I've done it → open the solution](solution.md)
```

---

## Answer key skeleton (`answer-key.mdx`, separate URL; Answer key tab)

Split out of the solution page so the four tabs of the interface each have their own file (DECISIONS #21). Front matter holds the values the "Check your answer" box compares against; they are served as `check.json`, never printed on the question page.

```markdown
---
problem: L1-P01
check:
  - {key: Re1000_psi_min, value: -0.118941, tolerance: 0.005, mode: rel, note: "source"}
---
import CsvTable from '../../../../components/CsvTable.astro';
import Figure from '../../../../components/Figure.astro';

<div class="panel-key">Which references, and why the graded value is the one it is.</div>

## Key quantities
<published values table; run results in their own columns, labelled with software and version>

<Figure src="L1/P01-…/fig/<name>.svg" alt="<finding>" caption="Fig. P01-n. <finding>" />
<Figure alt="…" caption="…" pending="<what run is needed>" />   <!-- no data yet: placeholder -->
<CsvTable src="L1/P01-…/data/<file>.csv" headers={[…]} />

## Sources
```

The question page's `check:` list gives the labels of the boxes; keys must match the answer key's `check:` keys.

## Solution page skeleton (`solution.mdx`, separate URL; Solution tab)

```markdown
---
problem: <ID>
---
import MenuPath from '../../../../components/MenuPath.astro';   <!-- and SoftwareTabs, Tab, Collapse, TryFirst, Figure, CsvTable -->

## 1. Pre-analysis   <!-- the answer key now lives in answer-key.mdx -->
<!-- Dimensionless numbers, regime decision, hand estimates, mesh-size estimate.
     Mirrors case sheet rows 1–5. Wrap worked numbers in <TryFirst>…</TryFirst> (revealed on click). -->

## 3. Fluent solution
<!-- Steps F1…Fn in Outline-tree order. Pure-default steps collapse into one line. -->

### F<n> · <Step name>
Menu path: <chip>Setup</chip> › <chip>Models</chip> › <chip>Viscous</chip>

| You will see | Choices | Pick | Why / when otherwise | Doc link |
|---|---|---|---|---|
| <exact 2025 R2 label> | <options> | **<pick>** | <reason; when you would pick otherwise> | [help](<2025 R2 URL>) |

<!-- A plain Markdown table with these five headers is styled as a decision table automatically
     (Pick column in the accent colour). Menu paths: <MenuPath path="Setup > Models > Viscous" />.
     Steps F1–F12 feed the step progress strip from their headings. -->

## 4. Fluent reference script
<Collapse title="Journal / PyFluent script (download)">
<script reproducing the verified setup, as a fenced code block>
</Collapse>

## 5. OpenFOAM solution
<SoftwareTabs>
<Tab name="OpenFOAM ESI">key dictionaries, decision tables, commands, test status</Tab>
<Tab name="OpenFOAM Foundation">key dictionaries, decision tables, commands, test status</Tab>
</SoftwareTabs>
<!-- The chosen tab is remembered site-wide. -->

## 6. Track S checklist
<complete reference settings list, generated from the script's settings dump>

## 7. Mistakes and what-ifs
| Mistake | What you would see | Measured or documented consequence |
|---|---|---|
<experiments to predict, then run>

## 8. Practitioner results
<table: contributor, date, software and version, track, mesh, key values, deviation, details link>

## 9. References and doc links
```

---

## Decision-table format

Columns, in this order: **You will see · Choices · Pick · Why / when otherwise · Doc link**

- *You will see*: the exact on-screen label from the Fluent 2025 R2 help.
- *Pick*: bold (rendered in the accent colour).
- *Doc link*: the 2025 R2 help page the row came from. If the guide is silent after chasing page by page, mark the row for the owner to confirm (marker convention: TO DEFINE).

## Wording rules (from the plan)

- Explain the *decision* behind each setting, not just the clicks.
- Question pages never show the solution.
- Results stated as "Fluent 2025 R2 reproduces the reference within X"; no new reference values.
- If a reference value can only be read off a graph, say so on the page and widen the pass band.
- From Level 2 on, explain only choices that are new or different; repeated defaults link back to the problem that explained them.
- Every figure has alt text describing the finding.

## Definition of done (copy into each problem's tracker check)

- [ ] Source opened, values transcribed with citation and table number
- [ ] Question page fits one screen (one A4 sheet in print)
- [ ] All downloads present and opened at least once
- [ ] Every Fluent decision-table row linked to a 2025 R2 help page or marked
- [ ] Fluent script run on the owner's PC reproduces the key
- [ ] ESI and Foundation cases run in WSL
- [ ] Track S checklist generated from the script's settings
- [ ] Owner practice run done and differences fixed
- [ ] Badges and tracker updated
