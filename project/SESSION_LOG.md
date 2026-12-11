# Session log

Append one entry per session, newest at the bottom. Keep each entry short and factual, so a different chat, account or AI can see exactly what happened.

Template:
```
## YYYY-MM-DD · <session title> · <tool/model used>
Goal:
Done:
Files produced/changed (repo paths):
Decisions (also in DECISIONS.md):
Tracker rows changed:
New sources / doc links:
Open items:
Next step:
```

---

## 2026-12-09 · Project setup from the plan · Claude (claude.ai project thread)
Goal: read the plan, draft project instructions and knowledge files, choose where tracker/decisions live, define next steps.
Done:
- Read the full plan doc via the Google Docs connector.
- Drafted project instructions (~390 words) and knowledge files 01–07; tracker with 30 rows, all badges pending.
- Owner asked for an app-like, easy-to-navigate interface; chose Astro on GitHub Pages for maximum control (owner: "Choose whatever gives you most control").
- Owner asked for a calmer, course-site (Udemy-like) look and real simulation figures like the P01 pilot. Mockup redone: white course layout, P01 page using the pilot's real OpenFOAM figures.
- Studied the pilot: figures are matplotlib plots of OpenFOAM run data (sampleLines, results.json, key_quantities.csv, GCI script); PDF built with WeasyPrint. Recorded this method in 02-style-guide.md.
- C1–C12 definitions taken from the pilot into 03-competency-map.md.
- Started this handoff log at the owner's request.
Files produced/changed: setup/project-instructions.md; setup/setup-notes.md; knowledge/01–07; cfd-practice/project/{HANDOFF.md, PLAN.md, SESSION_LOG.md, DECISIONS.md, tracker.csv, 01–05, 07}.
Decisions: see DECISIONS.md, rows 13–19.
Tracker rows changed: all created (pending).
New sources / doc links: Botella & Peyret DOI 10.1016/S0045-7930(98)00002-4 (from pilot); NaSt3DGP validation table (URL to record).
- Owner retired the Google Doc as source of truth. Plan ported to project/PLAN.md with the day's changes (Astro, course-style UI, figure method, project/ files); doc edits dropped, doc left unchanged. Knowledge files moved into project/.
Open items: 07-environment.md blanks; pilot open items unchanged (PLAN.md, "Open items carried from the pilot").
Next step: Phase 0 site skeleton chat.

## 2026-12-09 · Phase 0 site skeleton, P01 conversion and cloud OpenFOAM runs · Claude (claude.ai project thread, cloud container)
Goal: build the Phase 0 site skeleton as files in the repo layout; owner asked to keep going past Phase 0 until a real wall, with near-zero decisions, and to rename the project to CFD Learning by MWI with a minimal logo.
Done:
- Astro 7 site in `cfd-learning/`: config with GitHub Pages base path, content collections and schemas, base / course / problem / note layouts, all Phase 0 components, home page, problem browser with filters, level pages, progress page (localStorage, export/import), tags, blog, 404, Pagefind search.
- MWI logo, wordmark and favicon as hand-made SVG (lemniscate streamline + particle).
- L1-P01 converted from the pilot PDF and its embedded attachments: question page, separate answer key, solution (pre-analysis, Fluent F0–F12, OpenFOAM ESI/Foundation tabs and O2–O6, V&V, mistakes, troubleshooting, what-ifs), results tab.
- Re-checked the pilot's Re = 1000 Ghia and Botella & Peyret centreline values against the NaSt3DGP validation table: all 30 match.
- Tools: plot_p01.py (8 figures from real data), p01_run_figures.py, p01_validate.py, gci_celik2008.py (now takes a CSV), make_downloads.py (deterministic zips), fluent_msh2d.py (reproduces the pilot meshes exactly), run_p01.sh, foam_extract.py, check-data.mjs, check-links.mjs.
- OpenFOAM: v2606 source build started and stopped (too slow on 4 cores); installed ESI v2412 from conda-forge and ran all 6 P01 cases unchanged; results reproduce the pilot and the answer key; streamline and residual figures now from that run.
- CI: deploy.yml (configure-pages → build → deploy-pages), checks.yml (data, GCI, build/schema, internal links; weekly external links with lychee), ISSUE_TEMPLATE/result.yml.
- Verified: `npm run build` (63 pages), check-data 0 errors, check-links 0 broken, screenshots of home, browser, question, answer key, solution and phone width checked.
Files produced/changed (repo paths): everything under `cfd-learning/` (see README.md); project/{HANDOFF, PLAN (rename note, Phase 0 ticks, repo folder name), DECISIONS (20–31), SESSION_LOG, tracker, 01-page-template (answer-key.mdx, components), 02-style-guide (brand, fonts, colours, plot colours), 04-sources (NaSt3DGP URL and check, Celik, Auteri), 05-fluent-doc-index (17 help URLs from the pilot)}. Old folder `cfd-practice/` gets MOVED.md only.
Decisions (also in DECISIONS.md): 20–31.
Tracker rows changed: L1-P01.
New sources / doc links: NaSt3DGP applications page (opened); Fluent help URLs carried over from the pilot, not re-opened (ansyshelp was not reachable from the cloud).
Open items: Fluent journal + batch run + "check" rows + Track S checklist (owner's PC); ESI v2606 and Foundation runs (owner's WSL); Ghia Re = 100 Tables I–III against the paper; install guides and Outline-tree map need the owner's setup; Ansys Student screenshot terms; 07-environment blanks; GitHub repo creation.
Next step: owner creates the GitHub repo and commits; then the P01 Fluent-check chat on the owner's PC, or Phase 1 (L1-P02).

### 2026-12-09 (same session, continued): Phase 1 start, L1-P02
Done:
- L1-P02 plane Couette / Poiseuille / developing channel: question, answer key, solution, results tab, schematic.
- `tools/make_p02_cases.py` writes ESI and Foundation cases (periodic cyclic patches + meanVelocityForce; moving-wall Couette; developing 20 H channel) and 4 Fluent meshes via fluent_msh2d.
- Ran all ESI cases on v2412 on 20/40/80 cells across (`tools/run_p02.sh`): Poiseuille order 1.99, GCI 0.039 % bracketing the true 0.031 % error; Couette exact; developing 99 % length 4.68 m on all meshes.
- `tools/plot_p02.py`: 4 figures, run and key-quantity CSVs, exact profiles as CSV and Fluent XY. Downloads built by make_downloads.py (L1-P02 plan added).
- Verified: build 72 pages, check-data 0 errors, check-links 0 broken (1683 links), screenshots of the three P02 tabs checked.
Decisions: 32, 33.
Tracker rows changed: L1-P02.
Open items: P02 Fluent rows and run; P02 Foundation run; ESI v2606.
Next step: as in HANDOFF section 6.

### 2026-12-09 (continued): rest of Level 1 (P03, P04) and Level 1 page
Done:
- L1-P03 laminar pipe: cases (`tools/make_p03_cases.py`, wedge; Fluent axisymmetric meshes via new `fluent_msh2d.py pipe` with axis zone), runs (`tools/run_p03.sh`: icoFoam on 3 meshes, simpleFoam on 1), figures and data (`tools/plot_p03.py`), pages, downloads. Found and documented the simpleFoam-on-wedge dp/dx offset (annulus, slip-core, scalar laplacianFoam, icoFoam, angle, scheme and ν tests).
- L1-P04 flat plate: Blasius table opened (Hatta et al. 1985), cases (`tools/make_p04_cases.py`; Fluent mesh via `fluent_msh2d.py plate`, node-for-node equal to blockMesh), runs (`tools/run_p04.sh`), `tools/plot_p04.py`, pages, downloads; four far-field BC variants compared.
- P02 answer key: added the Durst channel correlation as an ungraded comparison (4.54 m vs 4.68 m).
- Level 1 page: learning goals and recommended order (catalogue.json `goals`/`order`).
- Verified: build 90 pages, check-data 0 errors (4 problems), check-links 0 broken (2216 links); P03/P04 pages screenshot-checked.
Decisions: 34–38.
Tracker rows changed: L1-P03, L1-P04.
New sources: Hatta et al. 1985 (opened); arXiv:1707.04947 (opened, quotes Durst 2005).
Open items: Fluent rows/runs for P01–P04; ESI v2606 and Foundation runs; source digit checks (Hatta, Durst original, Ghia Re 100).
Next step: as in HANDOFF section 6.

### 2026-12-09 (continued): Level 2 start, L2-P02
Done:
- Owner opened network access; torroja.dmt.upm.es reachable, NASA TMR fails TLS hostname check, UT Austin refuses.
- L2-P02 turbulent channel: DNS data (chan395.means/.reystress), cases (`tools/make_l2p02_cases.py`), runs (`tools/run_l2p02.sh`, 6 runs in 30 s), `tools/plot_l2p02.py`, pages, downloads, Fluent half-channel meshes.
- Verified: build 103 pages, check-data 0 errors (5 problems), check-links 0 broken (2571 links); answer-key page screenshot-checked.
Decisions: 39–41.
Tracker rows changed: L2-P02.
Open items: as before, plus NASA TMR access for the rest of Level 2.

### 2026-12-09 (continued): Level 3, L3-P02 and L3-P01 laminar
Done:
- L3-P02 heated cavity: source opened (arXiv:physics/0305049 Table 1), cases, 12 runs, GCI, figures (fields, Nu error vs mesh, centreline profiles, schematic), pages, Fluent meshes (`fluent_msh2d.py heatedcavity`, checked with fluentMeshToFoam), downloads.
- L3-P01 heated pipe, laminar part: reference values derived (`tools/l3p01_graetz.py`), cases, 6 runs, local Nu figure, pages, Fluent axisymmetric meshes, downloads.
- Verified: build 129 pages, check-data 0 errors (7 problems), check-links 0 broken (3306 links).
Decisions: 42–45.
Tracker rows changed: L3-P01, L3-P02.
Open items: L3-P01 turbulent part (source); L3-P02 velocity-maxima source; Foundation cases for both; Fluent and v2606 as before.

### 2026-12-09 (continued): Level 4 and 6 problems with exact answers
Done:
- L4-P02 Sod shock tube (exact Riemann solver, rhoCentralFoam, 6 runs incl. first-order and maxCo 0.2 lessons).
- L4-P03 supersonic wedge (exact oblique shock, rhoCentralFoam on 3 meshes, Fluent ramp mesh).
- L4-P04 circular Couette (exact solution, simpleFoam on 3 O-grids, Fluent O-grid mesh writer).
- L6-P01 two-stream binary diffusion (exact Fourier solution, scalarTransportFoam on 3 meshes).
- Owner's working rule added to HANDOFF section 3.
- Verified: build 181 pages, check-data 0 errors and 0 warnings (11 problems), check-links 0 broken (4855 links).
Decisions: 46–50.
Tracker rows changed: L4-P02, L4-P03, L4-P04, L6-P01.
Open items: Foundation cases for all new problems; Fluent for all; remaining problems need opened benchmark sources (see HANDOFF section 6).

### 2026-12-09 (continued): L5-P03, L6-P02, L4-P01, L5-P02
Done:
- L5-P03 particle settling (exact Stokes solution, icoUncoupledKinematicParcelFoam, 2 schemes × 5 time steps).
- L6-P02 T-junction mixing (mass balance 1/3 exact to 1e-7 %; area average 14 % high; outlet CoV with GCI).
- L4-P01 cylinder Re 100 (FEATFLOW DFG 2D-2 opened via mirror; pimpleFoam 4 200 / 16 800 / 37 800 cells; finest within 0.2 % Cd max, 0.5 % Cl max, 1.1 % St; order ≈ 2).
- L5-P02 rising bubble (FEATFLOW data files opened; interFoam 3 meshes; inside the bands but v_max 2 % low, not converging; open item).
- fluent_msh2d.py box writer; Fluent box meshes for L5-P02.
- Verified: build 231 pages, check-data 0 errors and 0 warnings (15 problems), check-links 0 broken (6494 links).
Decisions: 51–56.
Tracker rows changed: L4-P01, L5-P02, L5-P03, L6-P02.
Open items: L5-P02 interFoam velocity deficit (cause); Fluent meshes for L4-P01 and L6-P02; Foundation cases; Fluent and v2606 as before.

### 2026-12-09 (continued): L3-P05
Done:
- L3-P05 radiation in a square enclosure (black walls, exact view factors `tools/l3p05_exact.py`; fvDOM with 4–128 rays and 20²–160² cells; ray effect and its mesh dependence shown; Fluent box meshes).
- Verified: build 246 pages, check-data 0 errors and 0 warnings (16 problems), check-links 0 broken (6971 links).
Decisions: 57.
Tracker rows changed: L3-P05.
Open items: as before.

### 2026-12-09 (continued): L5-P01
Done:
- L5-P01 dam break: Martin & Moyce 1952 Part IV opened, table 1 read; interFoam on 20/40/80 cells per a (`make_l5p01_cases.py`, `run_l5p01.sh`, `plot_l5p01.py`): converged; time-aligned T at Z = 3 and 4 within 3 % of the 4½ in column. Fluent tank meshes (`fluent_msh2d.py tank`).
- Verified: build 257 pages, check-data 0 errors and 0 warnings (17 problems), check-links 0 broken (7381 links).
Decisions: 58–59.
Tracker rows changed: L5-P01.
Open items: as before.

### 2026-12-09 (continued): Fluent meshes for multi-block cases
Done:
- `tools/foam2d_to_fluent.py` + `tools/make_fluent_from_foam.sh`: Fluent meshes for L4-P01 (N2, N3) and L6-P02 (0.05, 0.025 m), each checked with fluentMeshToFoam + checkMesh. Pages and downloads updated.
Decisions: 60.
Tracker rows changed: L4-P01, L6-P02.

### 2026-12-09 (continued): L4-P05, skipped items
Done:
- L4-P05 sliding mesh in a Couette gap (exact answer; pimpleFoam with a rotating inner ring and a non-conformal cyclicAMI; 5 runs; torque within 0.15 / 0.012 / 0.010 % on N1 / N2 / N4; N4 stopped at t = 6 s).
- L3-P04 skipped (no openable data); L3-P03 left for a decision on its reference (DECISIONS 62). Level 2: NASA TMR still unreachable (curl TLS failure, WebFetch robots.txt unreachable).
- Verified: build 268 pages, check-data 0 errors and 0 warnings (18 problems), check-links 0 broken (7799 links).
Decisions: 61–62.
Tracker rows changed: L4-P05, L3-P04.

### 2026-12-09 (continued): L3-P03, multi-zone Fluent meshes
Done:
- L3-P03 redefined (owner chose "redefine with an exact answer"; reversible) as a balanced counterflow exchanger: two plug-flow water channels and a steel wall. Exact U and wall ratio θ (`tools/l3p03_exact.py`); chtMultiRegionSimpleFoam, three regions, frozen flow, 3 meshes (`make_l3p03_cases.py`, `run_l3p03.sh`, `l3p03_read.py`, `plot_l3p03.py`): U −0.49 / −0.12 / −0.03 %, order 1.99, extrapolated within 0.002 %; effectiveness 1.6 % above ε-NTU (entrance effect). Speed lowered from 2 to 1 mm/s after the first runs showed the middle was not fully developed (0.3 % tail). N = 8 dropped (about 1.4 s per iteration).
- `tools/foam2d_to_fluent.py` writes cell zones and two-sided walls; earlier meshes unchanged byte for byte. New Fluent meshes: L3-P03 (N1, N2), L4-P05 (N1, N2, rotor/stator with an interface pair). All checked with fluentMeshToFoam + checkMesh.
- L3-P05 Solution tab: ray-solver row corrected to PBiCG + DILU (it still said smoothSolver).
- Verified: build 284 pages, check-data 0 errors and 0 warnings (19 problems), check-links 0 broken (8325 links).
Decisions: 63–64.
Tracker rows changed: L3-P03, L4-P05.
Open items: as before (L5-P02 velocity deficit; Fluent and GitHub on the owner's side).

### 2026-12-09 (continued): L5-P04
Done:
- L5-P04 liquid-fluidised bed with the exact steady state and start-up of the two-fluid model (Wen–Yu drag): `l5p04_exact.py`, `make_l5p04_cases.py`, `run_l5p04.sh`, `plot_l5p04.py`; twoPhaseEulerFoam on 3 meshes; solid fraction within 0.1 %, pressure drop within 0.02 %, start-up rise speed within 0.4 %. My first derivation used fluid-only buoyancy (exponent 3.65); the runs showed 17 % disagreement, the correct balance (mixture pressure gradient, exponent 4.65) matches.
- Fluent column meshes via `make_fluent_from_foam.sh`.
- OpenFOAM v2606 source build restarted in the background (/opt/of).
- Verified: build 302 pages, check-data 0 errors and 0 warnings (20 problems), check-links 0 broken (8896 links).
Decisions: 65.
Tracker rows changed: L5-P04.

## 2026-12-09 · Laptop WSL: ESI v2606 Level 1 runs, NASA TMR retry · Claude (project thread, Remote Control on the owner's laptop SCP_ROG)
Goal: retry the NASA TMR download from the owner's PC; run the CFD Learning OpenFOAM cases in WSL at low priority without disturbing the owner.
Done:
- Found WSL Ubuntu-24.04 with apt OpenFOAM ESI 2606.0~rc2-1 and Ubuntu-22.04 with ESI v2412. No Foundation OpenFOAM in either; nothing installed.
- NASA TMR: TLS still fails from the laptop (cert CN redirect.larc.nasa.gov, SANs lack turbmodels.larc.nasa.gov). Not bypassed. Level 2 (P01, P03–P05) still blocked.
- Ran `tools/run_p01.sh`…`run_p04.sh` unchanged on v2606rc2 (nice 19, one core, 14:18–14:37 UTC) via `tools/wsl_run_l1_v2606.sh`. P01, P02, P03 icoFoam reproduce v2412 to the digit (same iteration counts, identical runs.csv / centreline files). P04 fine mesh Cf·√Re_x 0.668 at x ≈ 0.5.
- P03 simpleFoam wedge: dp/dx −0.319994 on v2606rc2 and on apt v2412 (`tools/wsl_p03_simple_v2412.sh`), exact −0.32. The 25 % offset of the cloud conda-forge v2412 run does not reproduce on either laptop build.
Files produced/changed (repo paths): cases/L1-P0{1..4}/runs/esi-v2606/**; cases/L1-P03/runs/esi-v2412-apt-laptop/developing-simpleFoam_ny20/centreline_p_U.xy; cases/run_v2606_laptop.log; tools/wsl_run_l1_v2606.sh; tools/wsl_p03_simple_v2412.sh; project/HANDOFF.md; project/SESSION_LOG.md.
Decisions (also in DECISIONS.md): none taken. DECISIONS 34 (P03 simpleFoam lesson) needs revisiting by the owner given the new result.
Tracker rows changed: none edited here (L1-P01..P04 ESI badges could note v2606rc2 run; P03 lesson pending owner decision).
New sources / doc links: none.
Open items: P03 simpleFoam lesson/DECISIONS 34; Foundation install (owner's yes needed); final v2606 vs rc2; NASA TMR cert.
Next step: owner decides on the P03 lesson and Foundation install; next WSL session can run the later problems' ESI zips on v2606.

### 2026-12-09 (continued, cloud): L6-P03, laptop notes merged
Done:
- Merged the laptop WSL v2606 notes (root-level HANDOFF/SESSION_LOG in /mnt/project-files) into project/, plus the laptop's tools/wsl_*.sh, cases/run_v2606_laptop.log and cases/L1-P0{1..4}/runs/esi-v2606 (and L1-P03 runs/esi-v2412-apt-laptop). P03 lesson text left unchanged (owner's call).
- L6-P03 redefined as a laminar plane jet (Bickley) with two tracers, started from the exact profiles: `l6p03_exact.py` (symbolic check), `make_l6p03_cases.py`, `run_l6p03.sh`, `plot_l6p03.py`; centreline within 0.07 % on 3 meshes. Round-jet wedge attempt lost momentum on every mesh and solver (DECISIONS 67). Fluent half-jet meshes.
- Verified: build 315 pages, check-data 0 errors and 0 warnings (21 problems), check-links 0 broken (9379 links).
Decisions: 66–67.
Tracker rows changed: L6-P03.

## 2026-12-09 · Launch the site on GitHub · Claude (laptop session, project thread)
Goal: put the site on GitHub and live on GitHub Pages; launch and usability first (owner's priority this week).
Done:
- The laptop folder held only the WSL run files, so the latest repo came from the cloud build as one zip (`cfd-learning-repo.zip`, then a refreshed copy with launch fixes) and was laid over `E:\Programming Projects\CFD Learning\cfd-learning`.
- Created the public repo https://github.com/master-worthy/cfd-learning (owner confirmed the `master-worthy` account), set Pages source = GitHub Actions, pushed `main` in two commits (import, launch fixes).
- Deploy to GitHub Pages and Checks both green on both pushes. Live: https://master-worthy.github.io/cfd-learning/ . curl crawl of linked pages: 244 checked, 0 broken; problem tabs, check.json, progress page, Pagefind and download zips return 200.
Files produced/changed (repo paths): .gitignore (adds `cases/*.log`, `cases/runs_*.csv`); project/HANDOFF.md; project/SESSION_LOG.md. Laptop scripts tools/wsl_run_foundation.sh and tools/wsl_run_later_v2606.sh committed.
Decisions (also in DECISIONS.md): none new.
Tracker rows changed: none.
New sources / doc links: none.
Open items: Node.js not installed on the laptop (only needed for local preview). Cloud threads still build in /mnt/project-files/cfd-learning/; their changes reach GitHub only via the laptop clone (zip and push) until a cloud session has push access.
Next step: owner practises on the live site; fix usability issues first.

## 2026-12-09 · Laptop WSL: Foundation v14 install and runs, ESI v2606 later problems · Claude (project thread, laptop)
Goal: owner said "do whatever, install whatever": install Foundation OpenFOAM, run the Foundation cases, and run the later problems on ESI v2606.
Done:
- Installed **Foundation OpenFOAM 14 (package openfoam14 20261008)** in WSL Ubuntu-24.04 at `/opt/openfoam14`. dl.openfoam.org redirects .deb downloads from https to plain-http SourceForge, which apt refuses; the .deb was fetched from https://downloads.sourceforge.net and its SHA256 checked against apt's signed index before install.
- **Foundation v14 runs** (`tools/wsl_run_foundation.sh`, nice 19, one core, ~55 min): all downloadable Foundation cases (L1-P01…P04, L2-P02), on the same mesh series as the ESI run scripts. Output `cases/<P>/runs/foundation-v14/`, summary `cases/runs_foundation-v14.csv`.
  - L1-P01: same iteration counts as ESI on all 6 meshes; centreline U matches ESI v2606 to ≤ 1e-10.
  - L1-P02: Poiseuille/Couette/developing profiles match ESI to 1e-8; dp/dx 0.1194029851 / 0.1198501873 / 0.1199625117, identical to ESI. `select all;` in fvConstraints works on v14.
  - L1-P04: velocity profiles at x = 0.5, 0.8 match ESI to ≤ 1e-9 on all 3 meshes; same iteration counts (176/163/437).
  - L2-P02 (SST ny 80, kepsWF ny 6 as downloaded): SST pressure gradient 1.005481978 vs ESI 1.005482195 (u_tau 1.0027 both).
  - L1-P03 (Foundation steady incompressibleFluid on the wedge; ESI uses transient icoFoam): axis velocity at x = 12 matches icoFoam on ny 10 (3e-7), but is 0.02 % low on ny 20 and **0.16 % low on ny 40** (1.9946 vs 1.9978; exact 2.0). The steady run stops at 187 iterations on residualControl p 1e-7 only (U left out); likely stopped before U converged on the fine mesh. Open item: tighten the stop criterion or compare at equal convergence.
  - Gap in this batch: `foamListTimes` does not exist in Foundation, so latest-time fields (U_cells.csv.gz, wallShearStress fields) were not saved; the graphUniform and wallShearStress postProcessing outputs and logs were saved.
- **ESI v2606rc2 later problems** (`tools/wsl_run_later_v2606.sh`, the repo run scripts with the tag changed to esi-v2606; nice 19, one core, ~54 min): L4-P04, L6-P01, L6-P02, L4-P02, L5-P03, L2-P02, L3-P01, L4-P03, L3-P05 (no 160×160 runs), L3-P02. Checked against the v2412 data CSVs on the site:
  - L2-P02: all 6 u_tau identical to v2412 (0.99075, 1.0027, 1.009, 0.95331, 0.95995, 0.95929).
  - L3-P02: SIMPLE iteration counts identical to v2412 on all 12 runs.
  - L4-P02: p*, u* at x = 0.586 identical (e.g. nx800 0.30314, 0.92742).
  - L4-P04: torque identical (0.207378 / 0.208912 / 0.209306 per m).
  - L5-P03: v_end identical for all 10 scheme/time-step runs.
  - L6-P01: wall values at x = 5, 10, 20 H identical on all 3 meshes.
  - L3-P01, L3-P05, L4-P03, L6-P02: ran to completion; outputs saved but not yet post-processed against v2412 (need the plot scripts).
Files produced (repo paths, git-ignored output): cases/*/runs/foundation-v14/**, cases/*/runs/esi-v2606/**, runs/L3-P02/*, runs/L3-P05/*, cases/runs_foundation-v14.csv, cases/run_foundation_laptop.log, cases/run_later_v2606_laptop.log. Scripts already committed: tools/wsl_run_foundation.sh, tools/wsl_run_later_v2606.sh.
Decisions: none.
Open items: Foundation P03 steady stop criterion (above); save latest-time fields in the Foundation driver (replace foamListTimes); post-process L3-P01/L3-P05/L4-P03/L6-P02 v2606 output; v2606 is rc2; L4-P01, L4-P05, L5-P01, L5-P02, L3-P03, L5-P04, L6-P03 not run on v2606 (long or new); Foundation cases for the later problems are not prepared.

## 2026-12-09 · Fluent material, figures and dark mode for Friday's practice · Claude (cloud, project thread)
Goal: owner's priority: Fluent material for every problem first, representative figures like P01's, a dark mode; then OpenFOAM. Owner practises in Fluent on Fri 11 Dec.
Done:
- Synced the cloud copy with GitHub (laptop scripts tools/wsl_run_foundation.sh and wsl_run_later_v2606.sh, .gitignore, HANDOFF, SESSION_LOG).
- Installed Foundation OpenFOAM 13 in the cloud from dl.openfoam.org (owner approved on the decision card); a partial L1-P01 run matched ESI iteration counts, then stopped once the laptop v14 results arrived.
- tools/plot_meshes.py: a mesh figure for 20 problems from the downloadable .msh, every boundary zone labelled with name and type; placed at the top of each Fluent section (<prefix>-fluent-mesh.svg).
- tools/plot_schematics.py: question-page schematics for the 18 problems that had none.
- Fluent help: crawled the public 2025 R2 User's Guide (tools/fluent_help_crawl.py); tools/fluent_help_check.py confirmed and linked 69 "check" rows (DECISIONS 68). L2–L6 Fluent tables now point to L1-P01 F3–F11 for the common steps.
- Dark mode (system default, header toggle, localStorage; Shiki dual theme) (DECISIONS 70). Hero button text colour fixed for dark.
- Merged laptop batch 2 (runs under cases/*/runs/foundation-v14 and esi-v2606; repo-level runs/ into runs/laptop-esi-v2606, DECISIONS 71); Foundation badges for L1-P01, P02, P04, L2-P02 pass and L1-P03 amber; ESI texts note the v2606rc2 re-runs.
Files produced/changed: tools/plot_meshes.py, plot_schematics.py, fluent_help_crawl.py, fluent_help_check.py; 20 solution.mdx; 18 index.md; 38 new SVGs; src/styles/global.css, components/TopBar.astro, layouts/BaseLayout.astro, pages/index.astro, astro.config.mjs; 10 index.md badge texts; project docs.
Decisions: 68–71. Tracker rows changed: L1-P01…L6-P03 (open items, Foundation badges).
New sources: Fluent 2025 R2 User's Guide pages (04-sources).
Open items: Fluent journals and on-screen confirmation of the remaining "check" rows (Friday, laptop); v2606 output post-processing for L3-P01, L3-P05, L4-P03, L6-P02; Foundation cases for L3+; L5-P02 velocity deficit; L3-P01 turbulent part.
Next step: owner practises on the live site in Fluent; push this build via the new repo zip.

## 2026-12-09 · Formatting pass: typeset maths, dark figures and logo · Claude (cloud, project thread)
Goal: owner found the pages unprofessional (plain-text formulae such as "Re_x", figures and logo not dark).
Done: KaTeX maths across the problem pages via tools/mathfix.py (196 lines; skips code, display maths, HTML and alt text); Re as \mathrm{Re}; src/lib/fmt.ts typesets data labels in CsvTable and AnswerCheck; figures and logo darkened by CSS in dark mode (automatic for new figures, opt out with class no-invert); KaTeX size 1.07em, tabular numbers, full-width tables. Heading "#" links already show only on hover. Checked L1-P04, L4-P01, L5-P04 in headless Chrome, light and dark.
Files: tools/mathfix.py, src/lib/fmt.ts, src/components/CsvTable.astro, AnswerCheck.astro, src/styles/global.css, 60+ problem .md/.mdx files. Decisions: 70 (amended), 72. Tracker: none.
Open items: plain variables in running text (x = 0.8 m) stay roman; frontmatter download labels stay plain.

## 2026-12-09 · Foundation cases for Level 3 to Level 6 (batch 1) · Claude (cloud, project thread)
Goal: owner's order, OpenFOAM Foundation for every existing problem after Fluent; worked unattended overnight.
Done: Foundation v13 cases written from the ESI cases (tools/make_<id>_foundation.py, run with tools/run_<id>_foundation.sh) and run in the cloud for L3-P02, L3-P03, L3-P05, L4-P02, L4-P03, L4-P04, L5-P03, L6-P01, L6-P02 (L3-P01 earlier). Results match ESI: identical for L3-P03, L3-P05, L4-P04, L6-P02; L3-P02 Nu within 0.02 % after raising Cv (DECISIONS 74); L4-P02/L4-P03 within 1e-4 (shockFluid vs rhoCentralFoam); L5-P03 same t63 once the opposite release offset is removed; L6-P01 fields equal to 1e-11 but the lineFace wall sample takes the downstream cell. Pages: Foundation tab, badge pass, download zip, data/run_foundation-v13.csv. Helper tools/set_foundation.py updates tab, badge and downloads. Token-economy working rules added to HANDOFF.
Cases written and tested, runs still going: L4-P01 (N3 long), L4-P05 (non-conformal coupling; N1/N2 within 0.15 % of ESI torque), L5-P01, L5-P02 (DECISIONS 75), L5-P04 (multiphaseEuler), L6-P03.
Files: tools/make_*_foundation.py, tools/run_*_foundation.sh, tools/set_foundation.py, tools/foundation_moment.py, tools/l5p02_foundation_init.py, tools/l5p02_foundation_history.py, plot scripts accept the foundation-v13 tag, cases/*/openfoam-foundation, cases/*/runs/foundation-v13, 12 problem pages, DECISIONS 73-75, tracker.
Open items: finish the runs above and their pages; a background run is stopped when the session restarts, so long runs are restarted from their last write.

## 2026-12-09 · Foundation cases, batch 2 · Claude (cloud, project thread)
Done: Foundation v13 runs and pages for L4-P05 (non-conformal coupling; torque −0.017 % on N4, extrapolated value exact, smaller velocity errors than ESI's AMI), L5-P01 (front times within 0.003 of ESI), L5-P02 (benchmark quantities within 0.0006), L5-P04 (multiphaseEuler; bed fraction and height within 0.05 %), L6-P03 (identical), and L4-P01 (see its page). The L5-P02 Foundation download now carries its two helper scripts. Long runs stopped by a session restart were restarted from their last write (L4-P01 N3) or rerun.
Files: problem pages and data for the six problems, tools/make_downloads.py, tools/make_l5p02_foundation.py (Allrun finds the init script in the zip or the repository), tracker.
Open items: every existing problem now has a Foundation case run on v13; laptop v14 re-runs are optional.
Open item (L4-P01): Foundation N3 differs from ESI N3 by up to 0.9 % (Cl max) while N1/N2 agree to 3-4 digits; N3 was restarted at t = 5 s. Re-run N3 uninterrupted (about 1.5 h on one core) to tell restart from solver differences.

## 2026-12-10 · Level 7 dynamic meshes · Claude (project thread "Plan dynamic meshing practice section")
Goal: plan Level 7 (every Fluent dynamic mesh option + OpenFOAM equivalents), then build it (owner: "start the dynamic meshing as well").
Done:
- Syllabus `project/08-dynamic-mesh-plan.md` (14 problems, coverage matrix from Fluent 2025 R2 UG §14.6); Level 7 added to PLAN.md, tracker.csv, catalogue.json; content.config.ts accepts level 7.
- L7-P01 piston in a slip channel (exact plug flow): ESI + Foundation cases (`make_l7p01_cases.py`, `make_l7p01_foundation.py`), 5 runs each (`run_l7p01.sh`, ESI v2412 conda-forge and Foundation v13 apt, cloud), `l7p01_exact.py` (data + figures), Fluent meshes (`fluent_msh2d.py piston`) and transient profile, pages, downloads.
- Verified: build OK (Level 7 page and l7-p01 pages), check-data 0 errors (22 problems), check-links 0 broken.
- L7-P04 piston in a closed tube (exact isentropic + piston shock): ESI + Foundation cases (`make_l7p04_cases.py`, `make_l7p04_foundation.py`), 5 runs each (`run_l7p04.sh`), `l7p04_exact.py`, Fluent tube meshes (`fluent_msh2d.py tube`) and profiles, pages, downloads. OpenFOAM stretches the mesh; layering is Fluent-side (ESI layerAdditionRemoval noted). Build 344 pages, check-data 0 errors (23 problems), check-links 0 broken.
- L7-P02 smoothing methods (DFG 2D-1, cylinder moved 0.05 m up and back, FEATFLOW reference opened): cases from L4-P01 (`make_l7p02_cases.py`), `run_l7p02.sh`, `l7p02_summary.py`; 9 ESI + 2 Foundation runs; all smoothers return the static answer; 0.1 m move inverts the mesh. nOuterCorrectors 2 needed with mesh motion on 16 800 cells.
- L7-P08 six DOF cylinder on a spring in a concentric annulus (exact confined added mass, derived): ESI + Foundation (`make_l7p08_cases.py`, `run_l7p08.sh`, `l7p08_exact.py`), Fluent annulus meshes + `sdof_spring.c`. Period -0.13 % (3 840 cells), -0.055 % (15 360 cells); 1 outer corrector grows, no relaxation blows up.
- L7-P10 overset (DFG 2D-1 cylinder moved 0.1 m and back, ESI only): `make_l7p10_cases.py`, `run_l7p10.sh`, `l7p10_summary.py`, `l7p10_celltypes.py`; moved = still to 0.003 % in C_D; C_D -1.9 %/-1.0 % (coarse/fine component); patchProbes needed (plain probes on the cylinder hit hole cells).
- L7-P03 cylinder oscillating in fluid at rest, Re 100, KC 5 (reference band: arXiv 2103.06210 Table 3, opened): `make_l7p03_cases.py`, `run_l7p03.sh`, `l7p03_summary.py`; Fluent triangle meshes by `fluent_tri2d.py` (gmsh). ESI and Foundation C_m 1.449, C_d 2.096 (inside 1.40-1.47 / 2.02-2.10); dt x2 same.
- L7-P12 eccentric journal bearing, moving wall vs MRF vs sliding (exact torque from Wannier 1950 via Basilisk wannier.c formulas, `wannier_exact.py`): `make_l7p12_cases.py`, `run_l7p12.sh`, `l7p12_summary.py`, Fluent meshes `fluent_bearing2d.py`. All within 0.22 % in ESI and Foundation; transient needs momentumPredictor no.
- Cloud machine restarted mid-run on 2026-12-11; P03, P10 fine runs continued from saved fields (noted on the pages). Build 417 pages, check-data 0 errors (28 problems), check-links 0 broken.

## 2026-12-10 · Micro-drills batch 1 · Claude (project thread "Expand problem set with micro-drills")
Goal: expand the problem set; first build drills for single settings and mistakes.
Done:
- Plan `project/09-drills-plan.md` (drill format, IDs, sets, new problems L1-P05, L1-P06, L3-P06, L3-P07, L4-P06).
- 68 drills in 9 sets under `src/content/learn/drills/`: OpenFOAM BC, fvSchemes, fvSolution, controlDict; Fluent inlets/outlets, walls, General, methods/controls, initialisation/convergence. Fluent labels marked help ✓ only where found on the linked public 2025 R2 help page (crawl + script check); the rest marked check.
- Verified: build OK, check-data 0 errors, check-links 0 broken.
Decisions: 80.
Open items: drills not yet tried in Fluent/OpenFOAM by the owner; demo drills have no figures yet; remaining sets (meshing, turbulence inputs, transient, blockMesh, checkMesh, run/restart, ESI vs Foundation) and the five new problems.


## 2026-12-11 · New topic areas, batch 1: L9-P01, L12-P01, L13-P01 · Claude (project thread "Add new CFD topic areas")
Goal: coverage check and plan for the new topic areas the owner listed (mesh studies, multiphase, particles, porous media, airfoils, supersonic, internal/external, cryogenics, sloshing, HVAC), then a first batch (owner: "some problems in the expansion set", priority 3).
Done:
- Plan `project/10-topic-expansion-plan.md` (Levels 8–16, about 40 problems, coverage table against Levels 1–7); PLAN.md section added; DECISIONS 90–93.
- L9-P01 converging–diverging nozzle (exact quasi-1D): ESI rhoCentralFoam and Foundation shockFluid cases (`make_l9p01_cases.py`), 2 cases × 3 meshes each (`run_l9p01.sh`, `l9p01_read.py`), exact script, figures (`plot_l9p01.py`), Fluent meshes, pages.
- L12-P01 packed-bed plug (Ergun → Darcy–Forchheimer, exact): ESI explicitPorositySource and Foundation porosityForce cases, 2 velocities × 4 meshes each; first-order error at the bed faces, extrapolated within 0.05 %; Foundation = ESI to all digits.
- L13-P01 free sloshing (exact linear frequency): ESI interFoam and Foundation incompressibleVoF cases from the L5-P01 case, cosine surface by `init_alpha.py`, interfaceHeight monitor; ESI 3 meshes within 0.2 %; Foundation runs.
- Fluent rows checked with the help crawl + `fluent_help_check.py` (14 rows linked); the rest marked check. Fluent meshes by `tools/make_fluent_expansion1.sh`.
- content.config.ts, src/lib/problems.ts and tools/set_foundation.py accept two-digit levels; catalogue.json has Levels 9, 12, 13.
Tracker rows added: L9-P01, L12-P01, L13-P01.
Open items: Fluent journals and runs (owner PC); ESI v2606 runs; the other ~37 problems of the plan.
