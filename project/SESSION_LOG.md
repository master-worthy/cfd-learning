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
