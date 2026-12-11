# CFD Learning (by MWI): Project Plan

Source of truth for the project plan, maintained in this repository. Ported on 2026-12-09 from the owner's Google Doc "CFD Practice Website Project Plan" (now kept only as history and inspiration) and updated for the decisions of that day: Astro instead of MkDocs Material, a course-style interface like the P01 pilot, figures only from real run data, and the project/ handoff log. Change this file only when the owner agrees a plan change, and log it in DECISIONS.md.

Renamed 2026-12-09 at the owner's request: the site is **CFD Learning**, published under the organisation name **MWI · Master Worthy Initiatives** (DECISIONS.md #20). The repository folder is `cfd-learning/`. Old names in history files (the Google Doc, the pilot PDF) are left as they were.

## Vision and principles

We are building a free, public, GitHub-hosted website of CFD practice problems, in the spirit of the CSWA/CSWP practice sites. A learner who works through it should be able to take any well-defined flow problem and set it up correctly in Ansys Fluent or OpenFOAM, knowing why each setting is what it is.

**Who it is for:** mechanical and aerospace students and early-career engineers who have Fluent (often the free Ansys Student build) or OpenFOAM, and who want structured practice instead of more video tutorials. The first user, and the person who sets the quality bar, is the project owner, who practises every problem himself.

**What makes it different from existing resources**

- Every problem is a well-posed question with free geometry, ready meshes and a published answer key. No CAD work is needed unless the learner chooses it.
- Every solution explains the decision behind each setting (the options on screen, the pick, why, and when you would pick otherwise), not just the clicks.
- Fluent and OpenFOAM (ESI and Foundation) are solved side by side, so the physics decisions are seen as separate from the software.
- Learners can practise only the part they want: geometry, meshing, setup, or the full run.

**Guiding principles**

1. **Answers come from published sources.** The answer key is benchmark data from papers or recognised databases, always linked. Claude never invents reference values.
1. **Every instruction is checked, and the page says how.** Each problem shows status badges for what has been verified and by what method.
1. **No copyrighted material is reproduced.** No Ansys help screenshots or text, and no figures copied from papers; schematics and plots are drawn new and data is cited.
1. **Questions come before answers.** Question pages never show the solution; solutions sit on a separate page.
1. **Free to host, free to use.** Static site on GitHub Pages, no accounts, no server, no paid services.
1. **Practitioners improve it.** The owner's results, and later other people's, are published on each problem with credit.
1. **One format everywhere.** Every problem follows the same template, so learners always know where to look and contributors know what to write.

## Content model

Each problem is two web pages (question and solution) built from one folder of source files. The P01 pilot PDF is the content reference; its length stays.

### Question page (one screen, no answers)

| Block | Contents |
|---|---|
| Header | Problem ID (e.g. L1-P01), title, level, competency tags (C1–C12), estimated time, difficulty, status badges |
| Statement | 1–2 paragraphs, physical description, steady/transient, 2D/3D |
| Schematic | New SVG drawing: geometry, dimensions, boundary conditions, report lines |
| Given data | Table: geometry, fluid properties, operating conditions, BCs |
| Deliverables | Numbered list of what to report |
| Pass criteria | Tolerances against the answer key, with the reason for the band |
| Downloads | Geometry (STEP/IGES), meshes (Fluent .msh, OpenFOAM case), reference data, scripts |
| Track picker | Buttons for tracks A, B, C, S with what each starts from |
| Source | Citation and DOI of the benchmark, link to the dataset |

### Solution page (separate URL, linked from the question page)

1. **Answer key:** published values table, one comparison plot, pass criteria, and notes on the reference's own accuracy (as with Ghia vs Botella in P01).
1. **Pre-analysis:** dimensionless numbers, regime decision, hand estimates, mesh-size estimate. Mirrors case sheet rows 1–5.
1. **Fluent solution:** steps in Outline-tree order. Each step = menu path + a decision table (You will see · Choices · Pick · Why / when otherwise · Doc link). Steps that are pure defaults collapse into one line.
1. **Fluent reference script:** the journal or PyFluent script that reproduces the verified setup, in a collapsible block with a download link.
1. **OpenFOAM solution:** tabs for ESI and Foundation; key dictionaries shown, decision tables for the choices, commands, test status.
1. **Track S checklist:** the complete reference settings list for comparison without running.
1. **Mistakes and what-ifs:** measured or documented consequences of common errors; experiments to predict then run.
1. **Practitioner results:** submitted results with version, track, mesh, values and notes.
1. **References and doc links.**

### Practice tracks

| Track | Starts from | Practises | Checked against |
|---|---|---|---|
| A · Full | Drawing or geometry file | Geometry, mesh, setup, solve, post | Answer key |
| B · Mesh | Geometry file | Meshing only | Reference mesh statistics and quality |
| C · Solver | Ready mesh | Setup, solve, post | Answer key |
| S · Setup drill | Ready mesh | Setup only, no run | Track S checklist |
| Script | Reference script | Reading and re-running the verified setup | Answer key |

The site recommends a full run (A or C) at least once per new kind of physics, and Track S for fast repetition.

### Verification badges (shown on every problem)

| Badge | Meaning | How it is earned |
|---|---|---|
| Answer key: published | Reference values come from a cited source | Source opened and values transcribed with a citation |
| Fluent paths: user guide | Menu paths and labels match the 2025 R2 help | Every decision-table row linked to a help page |
| Fluent settings: script | Option lists, defaults and results checked in Fluent 2025 R2 | Batch run on the owner's PC reproduces the answer key |
| OpenFOAM ESI: run | ESI case runs and reproduces the key | Run in the owner's WSL, current ESI release |
| OpenFOAM Foundation: run | Foundation case runs and reproduces the key | Run in the owner's WSL, current Foundation release |
| Practitioner results: n | Number of independent results submitted | Accepted submissions |

A badge shows grey (not yet), green (passed) or amber (passed with a noted difference).

### Shared pages (written once, linked from every problem)

- How to use the site, the tracks and the badges
- Case sheet (printable) and competency map C1–C12
- Verification methods: mesh study, Richardson extrapolation, GCI (Celik et al. 2008), with a worked example
- Convergence habits: residuals vs monitors vs imbalances
- Installing Fluent Student and OpenFOAM on Windows with WSL
- Fluent Outline-tree map: one page explaining every node once, which problem pages link into
- Glossary
- How to contribute results

## Website architecture

The site is a static Astro site with a custom course-style interface, built by GitHub Actions and served free by GitHub Pages. Running cost: zero. Optional cost: a custom domain (about ₹800–1,200 a year) if wanted later.

### Technology choices

| Need | Choice | Why |
|---|---|---|
| Site generator | Astro (static output) with our own components | Full control of the interface; content stays Markdown/MDX with front matter; little JavaScript shipped; static search with Pagefind; grows into notes, videos and a blog without restructuring |
| Hosting | GitHub Pages (public repo) | Free, HTTPS, deploys on every push |
| Build | GitHub Actions with Astro's official GitHub Pages action | Builds and deploys automatically; also runs link and data checks |
| Maths | remark-math with KaTeX | Equations for Re, GCI, y⁺ |
| Plots on pages | Static SVG/PNG made by Python (matplotlib) scripts in the repo from real run data, as in the P01 pilot; optional interactive Plotly embeds for answer-key plots | Static images load fast; interactive plots let learners hover values |
| Tables of reference data | CSV files loaded at build time by the page components | One source of truth: the same CSV feeds the page table, the plot and the download |
| Problem metadata | YAML front matter on each problem page, validated by Astro content-collection schemas | Drives cards, filters, badges and the progress tracker |
| Large files | GitHub Releases (meshes over ~50 MB), everything else in the repo | GitHub blocks files over 100 MB; Pages sites should stay under 1 GB |
| Comments and discussion (optional) | Giscus (GitHub Discussions widget) | Free, no separate accounts beyond GitHub, no ads |
| Analytics (optional) | None by default; GoatCounter if wanted | Free, privacy-friendly |

### Repository layout

```
cfd-learning/
├─ astro.config.mjs           site config, integrations
├─ package.json
├─ project/                   handoff log: HANDOFF, PLAN, DECISIONS, SESSION_LOG, tracker.csv, knowledge files
├─ src/
│  ├─ content/
│  │  ├─ problems/
│  │  │  └─ L1/P01-lid-driven-cavity/
│  │  │     ├─ index.md       question page
│  │  │     ├─ solution.mdx   solution page
│  │  │     ├─ results/       practitioner result YAMLs
│  │  │     ├─ data/          reference CSVs, settings checklist YAML
│  │  │     └─ fig/           generated SVG/PNG (from tools/ scripts)
│  │  ├─ start/  methods/  learn/  resources/  blog/  about/
│  ├─ content.config.ts       front-matter schemas
│  ├─ components/             problem header, badges, track picker, decision table, tabs, sidebar…
│  ├─ layouts/                base, course page, problem workspace, note
│  ├─ pages/                  routes (home, problem browser, progress…)
│  ├─ scripts/                progress tracker, filters, answer check
│  └─ styles/                 theme tokens
├─ public/files/L1-P01/       downloads (geometry, meshes, cases, scripts)
├─ tools/                     Python: figure scripts, mesh writers, GCI, page checks
├─ cases/                     master copies of OpenFOAM cases and Fluent scripts
└─ .github/
   ├─ workflows/deploy.yml    build + deploy
   ├─ workflows/checks.yml    build, schema, CSV and link checks
   └─ ISSUE_TEMPLATE/result.yml  practitioner result form
```

### Problem metadata (front matter of each question page)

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

badges: {answer: published, fluent_paths: guide, fluent_script: pending, esi: pass, foundation: pending, results: 0}

fluent_student_ok: true   # fits the 512K cell limit

Cards, filters, badges, the level pages and the progress tracker are all generated from these fields, so adding a problem means adding one folder.

### Build pipeline

1. Author edits Markdown, CSV or YAML (or Claude produces the files) and pushes to main.
1. checks.yml validates front matter against a schema, checks every CSV loads, and runs a link checker on internal links (external help links are checked weekly, not on every push, because Ansys help pages are slow).
1. deploy.yml builds the site and publishes it to Pages.
1. Figures are regenerated locally with tools/ scripts and committed; the build does not run CFD or heavy Python.

### Hosting limits to respect

- Repository and Pages site under 1 GB; individual files under 100 MB (warning at 50 MB).
- Fluent meshes are written in ASCII for small 2D cases; larger meshes go zipped to Releases with a link from the downloads table.
- No binaries of Ansys software or help content in the repo.

### Built to grow into a full CFD learning site

The practice problems are the first section of a wider CFD learning site. Notes, videos, PDFs and any other material can be added later without restructuring, because every kind of content is just a Markdown page in its own folder, tagged and linked the same way.

| Section (top tab) | What goes there | How it is stored |
|---|---|---|
| Home | Entry point, what's new, start paths | docs/index.md |
| Learn | The owner's notes: theory (governing equations, turbulence, discretisation), software how-tos, meshing guides | Markdown pages with maths and figures in docs/learn/<topic>/ |
| Practice | The problem set (levels, problems, certification) | docs/problems/ as described above |
| Resources | Curated links, the owner's PDFs, video lessons, reading lists | docs/resources/; own PDFs in the repo or Releases; videos embedded from YouTube |
| Methods | Verification, convergence, case sheet, glossary | docs/methods/ |
| Blog | Progress log, learnings, release notes of the site | Blog collection, src/content/blog/ |
| About | Project, how to contribute, licence | docs/about/ |

**Rules that keep it easy to extend**

- **Adding a page = adding a file.** Navigation is built automatically from folders (with an order field in front matter where needed), so no config file is edited for every new note.
- **One front-matter scheme for all content types:** type (note, problem, video, pdf, post), topics (e.g. turbulence, y+, meshing, VOF), level, related (IDs or paths). Cards, tag pages and "related" boxes are generated from it.
- **Tags tie everything together:** a tag index page generated from front matter lists everything; a note on y⁺, the problems that need it (L2-P01, L2-P02) and a video on wall functions all appear under the same tag.
- **Related-content boxes** at the foot of every page: problems link to the notes that explain their theory, and notes link to the problems that practise it.
- **Videos:** hosted free on YouTube (public or unlisted) and embedded; never stored in the repo. A video page holds the embed, a summary, timestamps and links to related notes and problems.
- **PDFs:** the owner's own PDFs in the repo (small) or Releases (large) with an inline viewer link; third-party PDFs are linked to their original source, not re-hosted, unless their licence allows it.
- **Writing without Git:** notes can be edited in GitHub's web editor, or written in Obsidian with the vault pointed at docs/ (plain Markdown, so the same files work in both), then committed with GitHub Desktop.
- **Search** covers every section, so a learner who searches "PISO" finds the note, the problems and the video together.

## UI and UX design

The site should feel like a clean engineering reference with a practice workbook built in: calm, technical, fast, and readable on a laptop beside Fluent or on a phone during a commute. The look follows the P01 pilot and course sites: white pages, navy headings, clear tables and a course-content sidebar. Everything below is built as Astro components, and pages still read without JavaScript.

### Look and feel

- **Palette:** deep navy primary (close to the P01 cover, #0f2f57), orange accent for actions and the lid-style highlights (#f47230), teal for OpenFOAM content, orange-red for Fluent content. Software colour coding is used consistently on tabs, boxes and badges.
- **Light mode by default:** a calm course-site look like the P01 pilot (white pages, navy headings, clear tables); dark mode optional later. Figures are white-background plots of real run data, like the pilot's.
- **Type:** Inter + JetBrains Mono via Google Fonts; generous line height; tables in tabular numerals so reference values line up.
- **Density:** wide content column for decision tables (wide main column beside the course sidebar), sticky table headers, and horizontal scroll on phones rather than squeezed text.
- **Iconography:** one open-source stroke icon set for tracks (A pencil-ruler, B grid, C play, S checklist), difficulty dots, and badge states.

### Site navigation

- **Top tabs:** Home · Learn · Practice · Resources · Methods · Blog · About. Each tab has its own left sidebar, so the menu stays short however large the site grows; Contribute sits under About and is linked from every problem.
- **Problems tab left sidebar:** levels as collapsible sections (L1 Core workflow → L6 Species, then Certification), problems listed with their ID and short title.
- **Right sidebar:** "On this page" table of contents, so long solution pages are easy to jump through (Answer key, Pre-analysis, Fluent F1–F12, OpenFOAM O1–O6, …).
- **Search:** built-in full-text search across all problems and methods (search "PRESTO" and every page that discusses it appears).
- **Breadcrumbs and next/previous:** at the foot of each problem, links to the previous and next problem in the level, and back to the level.

### Home page

1. One-line pitch and two buttons: "Start with P01" and "Browse problems".
1. A row of four cards explaining the tracks (A, B, C, S) in one sentence each.
1. A level map: six level cards in a row (scrolling on phones), each showing problem count, physics covered, and the learner's own progress if they have ticked problems.
1. "How answers are checked": a three-step strip (published benchmark → script-verified setup → practitioner results) linking to the badges page.
1. Latest additions and recently submitted results.

### Problem browser

- **Card grid**, one card per problem: ID, title, a small thumbnail of the schematic, level, difficulty dots, estimated time, physics chips (laminar, turbulent, heat transfer, VOF, species…), badge row, and a Student-licence-friendly marker.
- **Filters** across the top (plain JavaScript over the YAML-generated card data): level, physics, software verified, tracks available, difficulty, "not yet done by me".
- **Sort:** by level order (default), by time, by newest.

### Question page layout

- A header band with the problem ID, title, tags and badges.
- Two columns on desktop (statement, data and deliverables left; schematic and pass criteria right), one column on mobile.
- Downloads as a compact table with file type icons and sizes; each file has a one-line description of what it is for (which track).
- **Track picker:** four buttons; choosing one highlights the matching downloads and shows a short "start from here" note. The choice is remembered per problem in the browser.
- A clear button at the foot: "I've done it → open the solution". The solution is never on the same page.

### Solution page layout

- **Answer key first**, inside a highlighted panel, with the pass criteria and an expandable table of the full reference data.
- **Software tabs** (our own component, linked site-wide): Fluent · OpenFOAM ESI · OpenFOAM Foundation. Choosing a tab once switches every tab set on the site, so a Foundation user sees Foundation by default everywhere.
- **Decision tables** with the Pick column visually emphasised (bold, accent colour) and the doc link as a small icon; each step heading gets a permalink so learners can share "F8 · Solution methods".
- **Step progress strip** at the top of the Fluent section (F1 … F12) that highlights the current step while scrolling.
- **Collapsible blocks** for long material: full scripts, full dictionaries, extended reasoning, troubleshooting.
- **Hidden-answer blocks** for the Pre-analysis: "Try it yourself first" with the worked numbers revealed on click.
- **Copy buttons** on every code block, file path and menu path.
- **Menu paths** rendered as keyboard-style chips (Setup › Models › Viscous) styled as keys.

### Learner progress (no accounts)

- A "Mark as done" control on each problem with the track used (A/B/C/S) and an optional note of the learner's own key result.
- Stored only in the browser's local storage; a progress page shows ticks per level and an export/import button (JSON) so learners can move between devices.
- Nothing is sent anywhere; the page says so.

### Practitioner results display

- A table per problem: contributor, date, software and version, track, mesh, key values, deviation from the answer key, link to details.
- Once a problem has five or more results, a small dot plot shows where people land relative to the pass band.

### Accessibility and performance

- Every figure has alt text describing the finding; colour is never the only signal (badges carry text, plot series carry markers and labels).
- Contrast checked in both themes; the palette validated for colour-blind separation.
- Pages load without JavaScript (filters and progress degrade gracefully); images lazy-loaded; target under 1 MB per page excluding downloads.

### Print and offline

- A print stylesheet so any problem prints cleanly (question page on one A4 sheet, like the pilot).
- Optional later: a per-level PDF built by a plugin (e.g. a WeasyPrint print step, as used for the pilot) for offline use, generated from the same Markdown.

## Production and verification workflow

Every problem goes through the same nine steps, from source selection to publication. Claude does steps 1–5 and 7; the owner does step 6 and approves step 8.

1. **Select and confirm the source.** Find the benchmark paper or database, open it, and confirm the reference data is freely accessible (table in the paper, NASA TMR, ERCOFTAC, a university validation page). Record the DOI and the exact table or figure used. If a value can only be read off a graph, say so on the page and widen the pass band.
1. **Write the question page.** Statement, new schematic, given data, deliverables, pass criteria (with the reason for the tolerance), downloads list, source citation, metadata YAML.
1. **Prepare the files.** Geometry (STEP/IGES via gmsh/OCC), meshes (Fluent 2D ASCII writer from the pilot, or Fluent Meshing script output), OpenFOAM cases in both syntaxes, reference data as CSV and as Fluent XY files for Load File.
1. **Write the Fluent solution from the user guide.** For each step, read the 2025 R2 task-page and dialog reference sections and use the exact on-screen labels and menu paths. Every decision-table row links to the page it came from. Rows the guide does not cover get chased page by page; only if the guide is silent does a row stay marked for the owner to confirm.
1. **Write the reference scripts.** A Fluent journal (text commands) and, where PyFluent works with the Student build, a PyFluent script that reproduces the setup exactly, plus a settings dump used to build the Track S checklist.
1. **Run the checks on the owner's PC (no GUI control).** Through the Claude desktop app's command line, limited to one connected folder:
   - Fluent in batch mode (for example fluent 2ddp -g -t4 -i run.jou) or PyFluent: confirms option lists and defaults the decision tables quote, and that the setup reproduces the answer key within the pass band.
   - OpenFOAM in the owner's WSL with current ESI and Foundation releases: one run on the problem's own mesh to confirm the case files work and reproduce the key.
   - No clicking, no screenshots, no window control.
1. **Reconcile.** Any difference between script output and the page is fixed on the page. Badges are set from the results. Results are stated as "Fluent 2025 R2 reproduces the reference within X"; no new reference values are created.
1. **Owner practice run.** The owner works the problem on whichever track he chooses, records what tripped him up, and confirms the GUI navigation rows. Fixes go back into the page; the run becomes the first practitioner result.
1. **Publish.** Merge to main, the site rebuilds, the status tracker is updated.

### What Claude does not do

- No new reference values, mesh-convergence studies or extrapolated "answers" unless the published source lacks something essential and the page flags it clearly.
- No reproduction of Ansys help screenshots or text, and no figures copied from papers.
- No control of the owner's screen.

### Definition of done for a problem

- ☐ Source opened, values transcribed with citation and table number
- ☐ Question page fits one screen (one A4 sheet in print)
- ☐ All downloads present and opened at least once
- ☐ Every Fluent decision-table row linked to a 2025 R2 help page or marked
- ☐ Fluent script run on the owner's PC reproduces the key
- ☐ ESI and Foundation cases run in WSL
- ☐ Track S checklist generated from the script's settings
- ☐ Owner practice run done and differences fixed
- ☐ Badges and tracker updated

## Practitioner results

The owner's own runs are the first and most important contributions; the same mechanism later opens to the public. Each result is a small YAML file in the problem's results/ folder, rendered into the results table.

### What a result contains

contributor: "Owner name or handle"

date: 2027-01-15

software: "Fluent 2025 R2 Student"   # or "OpenFOAM v2606", "OpenFOAM 14"

track: C                               # A, B, C or S

mesh: {source: provided, cells: 16384, type: uniform quad}

key_settings: "Coupled, 2nd-order upwind, residuals 1e-6"

values:

  Re1000_u_min: -0.3852

  Re1000_psi_min: -0.1180

deviation_from_key: "max |du| 0.006, inside band"

first_attempt_issue: "Forgot to assign the new material to the cell zone"

time_spent: "2 h"

screenshots: [fig/owner-p01-contours.png]   # optional, own screenshots only

### How the owner submits

1. Practise the problem; save the numbers the deliverables ask for.
1. Paste them into the next chat in the project (or fill the YAML template); Claude formats the file, checks the values against the key, and writes the deviation line.
1. Optional screenshots: own screenshots only, cropped to the relevant panel or plot, with licence and account details out of frame. Check the Ansys Student licence terms on publishing screenshots before the first one goes live.
1. Commit, and the problem's results table and badge count update.

### How the public submits (Phase 7 onward)

- A GitHub issue form (.github/ISSUE_TEMPLATE/result.yml) with the same fields; no Git knowledge needed.
- The owner reviews, labels it accepted, and the YAML is added (by hand or a small Action).
- Results outside the pass band are still welcome: they are shown with their stated cause, which is often the most useful content on the page.

### How results are used

- The "what you would see" column in Mistakes gains real first-attempt errors.
- Once a problem has about five results, the spread becomes the realistic expectation ("most land within 0.004 of Ghia").
- Repeated difficulties on one step trigger a rewrite of that step.

## Problem catalogue

Twenty-six problems in six levels plus a four-problem certification set, all built on public benchmarks or exact solutions. Sources marked "confirm" are the intended reference and get checked in workflow step 1; only P01's sources have been opened so far. All 2D cases fit the Ansys Student limit (512K cells as stated by Ansys forum staff).

### Level 1 · Core workflow (C1–C3, C6, C9, C11)

| ID | Problem | Reference | New skills |
|---|---|---|---|
| L1-P01 | Lid-driven cavity, Re 100 / 1000 | Ghia et al. 1982; Botella & Peyret 1998 (opened) | Whole workflow, moving wall, closed-domain pressure, mesh study |
| L1-P02 | Plane Couette and Poiseuille channel | Exact solutions | Inlet/outlet BCs, periodic BC, fully developed flow |
| L1-P03 | Laminar pipe, developing flow | Hagen–Poiseuille; entrance-length correlation (confirm) | Axisymmetric 2D, axis BC, entrance length |
| L1-P04 | Laminar flat plate | Blasius solution | Far-field placement, boundary-layer resolution, profile extraction |

### Level 2 · Turbulence and walls (C4, C8, C10)

| ID | Problem | Reference | New skills |
|---|---|---|---|
| L2-P01 | Turbulent flat plate | NASA TMR (grids + reference Cf) | y⁺ and first-cell height, SA/SST, wall functions vs resolved |
| L2-P02 | Turbulent channel, Reτ = 395 | Moser, Kim & Mansour DNS 1999 (confirm) | Periodic with pressure gradient, law of the wall |
| L2-P03 | 2D bump in channel | NASA TMR | Imported grids, grid family, Cp/Cf comparison |
| L2-P04 | NACA 0012, angle-of-attack sweep | NASA TMR; Ladson data | Far field, lift/drag reports, parametric runs |
| L2-P05 | Backward-facing step | Driver & Seegmiller (NASA TMR) | Separation, reattachment, model comparison |

### Level 3 · Heat transfer (C4, C5, C7)

| ID | Problem | Reference | New skills |
|---|---|---|---|
| L3-P01 | Heated pipe, laminar and turbulent | Graetz/Shah–London; Dittus–Boelter, Gnielinski | Energy equation, thermal BCs, Nu extraction |
| L3-P02 | Natural convection in a heated square cavity | de Vahl Davis 1983 (confirm) | Buoyancy, Boussinesq, gravity, operating density |
| L3-P03 | Concentric-tube heat exchanger (CHT) | ε-NTU hand calculation | Solid zones, coupled walls, conjugate heat transfer |
| L3-P04 | Turbulent impinging jet | Baughn & Shimizu; ERCOFTAC (confirm) | Stagnation heat transfer, model sensitivity |
| L3-P05 | Radiation in an enclosure | Analytical view-factor or published benchmark (confirm) | Radiation models (DO, S2S) |

### Level 4 · Transient, compressible, moving (C7, C8)

| ID | Problem | Reference | New skills |
|---|---|---|---|
| L4-P01 | Cylinder in cross-flow, Re = 100 | DFG benchmark 2D-2 (Schäfer & Turek 1996) | Transient, time step, CFL, monitors, FFT |
| L4-P02 | Sod shock tube | Exact Riemann solution | Density-based solver, transient compressible |
| L4-P03 | Supersonic wedge | Oblique-shock relations | Pressure far field, shocks, adaption |
| L4-P04 | Rotating cylinder or Taylor–Couette | Exact solution | Moving reference frame vs moving wall |
| L4-P05 | Oscillating or sliding-mesh case | Published benchmark (confirm) | Sliding mesh / dynamic mesh |

### Level 5 · Multiphase (C4–C8)

| ID | Problem | Reference | New skills |
|---|---|---|---|
| L5-P01 | 2D dam break | Martin & Moyce 1952 (confirm) | VOF, patching, transient free surface |
| L5-P02 | Rising bubble | Hysing et al. 2009 (confirm) | Surface tension, interface schemes |
| L5-P03 | Particle settling (DPM) | Stokes terminal velocity | Discrete phase, injections, coupling |
| L5-P04 | Bubble column or fluidised bed | Published benchmark (confirm) | Eulerian multiphase, drag laws |

### Level 6 · Species transport (C4, C5)

| ID | Problem | Reference | New skills |
|---|---|---|---|
| L6-P01 | Binary diffusion in a channel | Analytical solution | Species transport, mass-fraction BCs |
| L6-P02 | T-junction mixing | Mass balance and mixing index; published data if found (confirm) | Mixture properties, mixing metrics |
| L6-P03 | Coaxial jet mixing | Free-jet correlations; ERCOFTAC (confirm) | Turbulent mixing, Schmidt number |

### Level 7 · Dynamic and moving meshes (added 2026-12-10, owner's yes; built after existing problems)

Fourteen problems, L7-P01 to L7-P14, covering every Fluent 2025 R2 dynamic mesh option plus OpenFOAM ESI/Foundation equivalents. Full syllabus, references and coverage matrix: `08-dynamic-mesh-plan.md`.

### Levels 8–16 · New topic areas (added 2026-12-11, owner's go-ahead; built after Level 7 and the micro-drills)

Meshing and verification (L8), compressible and supersonic (L9), external aerodynamics and airfoils (L10), internal flows and losses (L11), porous media (L12), multiphase and sloshing (L13), particles and sprays (L14), cryogenics (L15), HVAC (L16): about 40 problems, exact answers first. Coverage check, syllabus and references: `10-topic-expansion-plan.md`. Built so far: L9-P01, L12-P01, L13-P01.

### Certification (blind, timed, statement + answer key only)

| ID | Problem | Reference | Pass criterion |
|---|---|---|---|
| CERT-1 | Turbulent channel, Reτ = 395 | DNS | u⁺ profile and Cf within 5% |
| CERT-2 | Concentric-tube heat exchanger | ε-NTU | Outlet temperatures within 3% |
| CERT-3 | Rising bubble or dam break | Hysing / Martin & Moyce | Key metric within 5% |
| CERT-4 | Coaxial jet mixing | Correlations | Centreline decay trend matched |

The Ansys Fluent Tutorial Guide and Cornell SimCafe stay as optional "extra guided practice" links at the end of each level; their content is not reproduced.

## Phases and tasks

Eight phases, each ending at a gate the owner signs off. Dates are not fixed; the pace follows the owner's practice.

### Phase 0 · Foundations (site skeleton and P01)

- ☐ Create the public GitHub repository and enable Pages
- ☑ Astro config: theme colours, fonts, top navigation, course sidebar, search (Pagefind), software tabs, collapsible blocks, maths, code copy, GitHub Pages deploy (2026-12-09)
- ☑ Components: problem header with badges, track picker, downloads table style, menu-path chips (2026-12-09)
- ☑ Front-matter schema and the checks workflow (schema, CSV load, internal links) (2026-12-09)
- ☑ Card generator for the problem browser and level pages; filter script (2026-12-09)
- ☑ Learner progress script (local storage, export/import) (2026-12-09)
- ◐ Shared pages: how to use, tracks, badges, case sheet, competency map, GCI method, convergence habits written; install guides (Windows + WSL) and Fluent outline-tree map are drafts waiting on the owner's setup details (2026-12-09)
- ◐ Convert P01 from the pilot: question page, answer key, solution page, data CSVs, figures as SVG, downloads done; streamline and residual figures wait for a run; Fluent reference script and Track S checklist wait for the owner's PC (2026-12-09)
- ☐ Set up the owner's PC for script checks: Claude desktop app, connected folder, Fluent batch mode test, PyFluent test with the Student build, WSL with current ESI and Foundation
- ☐ Close P01 open items (section 10)
- **Gate:** site live with P01 complete and all badges green or explained

### Phase 1 · Level 1 (P02–P04)

- ◐ Workflow steps 1–9 for each problem (P02, P03, P04: steps 1–5 and 7 done on the OpenFOAM side, 2026-12-09; Fluent rows, Fluent batch runs and Foundation runs pending)
- ☑ Level 1 landing page with learning goals and the recommended order (2026-12-09)
- **Gate:** owner has practised all of Level 1; first practitioner results published

### Phases 2–6 · Levels 2 to 6

- ☐ Same per-problem workflow; one level per phase
- ☐ Per level: landing page, a short "what's new in this level" note listing the Fluent panels and OpenFOAM dictionaries met for the first time
- ☐ From Level 2 on, problems only explain choices that are new or different; repeated defaults link back to the problem that explained them
- **Gate per level:** all problems with verified badges and the owner's practice run done

### Phase 7 · Certification and public launch

- ☐ Write the four blind certification problems (statement and key only; solution pages hidden behind a separate link)
- ☐ Issue form for public result submissions; Giscus discussion per problem (optional)
- ☐ Accessibility and performance review; print stylesheet check
- ☐ Announce: a short post with what the site offers and how to contribute
- **Gate:** public launch

### Ongoing

- ☐ Weekly external link check (Ansys help URLs move between releases)
- ☐ When Fluent 2026 R1/R2 Student is released: re-run all reference scripts, update labels that changed, keep a changelog per problem
- ☐ Merge practitioner results; rewrite steps that keep tripping people up

## Working across chats (any chat, account or AI)

The `project/` folder holds everything a new session needs, so work can resume in a different chat, account or AI tool without re-explaining the project. Until GitHub is connected it is delivered as files; afterwards it is committed with the site.

### Project files

| File | Contents | Updated when |
|---|---|---|
| project/HANDOFF.md | Start here: what the project is, rules, stack, current status, next step | End of every session |
| project/PLAN.md | This plan | A plan change is agreed |
| project/DECISIONS.md | Every decision, numbered, never deleted (superseded instead) | A decision is made |
| project/SESSION_LOG.md | One entry per session: goal, done, files, decisions, open items, next step | End of every session |
| project/tracker.csv | One row per problem: phase, each badge, open items, last updated | End of every session |
| 01-page-template.md | Question and solution page skeletons, decision-table format, wording rules | The template changes |
| 02-style-guide.md | Interface direction, figure method, naming, colour use | Rarely |
| 03-competency-map.md | C1–C12 definitions (from the pilot) | Rarely |
| 04-sources.md | Every verified source: citation, DOI, which table, access notes | Each problem's step 1 |
| 05-fluent-doc-index.md | Verified 2025 R2 help URLs per dialog and task page | Whenever a new page is used |
| 07-environment.md | Owner's PC details for script runs | When the setup changes |
| P01 pilot PDF | The pilot edition, content and figure reference | Once |

### Chat structure

- **One chat per problem** (or per small group in later levels). The opening message names the problem ID and the workflow step.
- **Separate chats for site work** (components, scripts, CI) so problem chats stay focused on content.
- **A short review chat at each phase gate** to check the tracker, open items and consistency across problems.

### Standard opening message for a problem chat

> Problem: L1-P02 (Couette/Poiseuille). Step: 1-5 (source, question page, files, Fluent from the guide, scripts). Read project/HANDOFF.md, project/PLAN.md and 01-page-template. Output: the problem folder as files, plus the project/ updates.

### Getting files into the repository

- **Now:** Claude writes the files in the repository layout; the owner commits them with GitHub Desktop or the web upload.
- **Later:** connect GitHub so Claude can commit to a branch and open a pull request for the owner to review and merge.
- Either way, main only changes through the owner's merge.

### Rules for every session

- Answer keys only from opened sources, cited with table numbers.
- Fluent labels and paths only from the 2025 R2 help; anything unconfirmed is marked.
- Figures only from real run data via scripts in tools/; no illustrative or AI-made plots.
- Script checks only through the command line on the owner's PC; no screen control, no screenshots.
- Before the session ends: update HANDOFF.md (status, next step), add a SESSION_LOG.md entry, add DECISIONS.md rows, update tracker.csv.

## Risks, open items and decisions

### Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Fluent labels change between releases | Decision tables go stale | Pin to 2025 R2; re-run scripts and update on each new Student release; per-problem changelog |
| Ansys help URLs move | Broken doc links | Weekly link check; keep 05-fluent-doc-index.md as the single place to fix |
| PyFluent does not work with the Student build | No Python route for script checks | Fall back to Fluent journals in batch mode |
| A benchmark's data is only in a paywalled paper | Cannot cite exact values | Prefer open sources (NASA TMR, ERCOFTAC, exact solutions); use values quoted in open validation reports with both citations |
| Claude transcribes a value wrongly | Wrong answer key | Values copied from opened sources only; every table cross-checked by the script run and the owner's run |
| Screenshot licensing | Takedown risk | Only own screenshots; check the Ansys Student terms before the first is published |
| Repository grows past Pages limits | Build or deploy fails | Big meshes in Releases; ASCII meshes only for small 2D cases |
| Scope creep | Levels never finish | Definition of done per problem; phase gates |

### Open items carried from the pilot

- ☐ Run the Foundation (openfoam.org) P01 cases
- ☐ Re-run the ESI P01 cases on a current release (the pilot used v1912, whose function objects crashed with a packaging fault)
- ☐ Check Ghia's Re = 100 primary-vortex values against the paper's table
- ☐ Confirm from the 2025 R2 help: Create/Edit Materials dialog labels; the Facet Minimum surface report type; the default residual criterion value
- ☐ Find how to export Fluent's case settings summary for Track S
- ☐ Test PyFluent with Fluent 2025 R2 Student
- ☐ Read the Ansys Student terms on publishing screenshots

### Decisions log

Kept in project/DECISIONS.md.
