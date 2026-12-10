# 02 · Style guide

Site name: **CFD Learning**, by **MWI · Master Worthy Initiatives** (DECISIONS #20). Logo: `public/brand/mwi-mark.svg` (an infinity loop drawn as one navy streamline with an orange particle), `mwi-logo.svg` (mark + wordmark), `favicon.svg`; hand-made SVG, generated from the lemniscate equation, no AI images. Tone: chill and personal ("built for my own practice, shared because it might help you"), still precise.

Source: PLAN.md, plus the owner's 2026-12-09 direction: "GitHub hostable first; then a great, easy-to-navigate, well-structured UI, not a website showing documents." Items not yet settled are marked **TO DEFINE**.

## Interface direction (course site, like the P01 pilot book)

Owner direction, 2026-12-09: calm, study-friendly, course-site look (Udemy-like), not flashy; figures like the P01 pilot. Reference mockup: "CFD Practice site: interface direction" canvas.

- **Light, white pages**, navy headings, thin grey borders, one navy primary button per screen. Dark mode optional later, never the default.
- **Home = course landing**: navy title band, "What you'll be able to do" checklist, Course content accordion (levels → problems, with ID and reference), How to practise (tracks), a side card with "Start P01" and progress.
- **Problem = course player**: left "Course content" sidebar (problems in the level with tick boxes, other levels below), main column with the problem ID, title, competencies, time, badges, then tabs **Question · Answer key · Solution · Results**. "I've done it → open the answer key" at the foot of the question.
- **Question tab mirrors the pilot's question page**: statement, Given data table, Report (deliverables), Fig. P01-1 on the right, the green Pass criteria box, source citation, downloads table filtered by the chosen track.
- **Tables like the pilot**: grey header row, thin row rules, tabular numerals; decision tables with the Pick column bold in orange-brown (`#c2541d`).
- **Navigation**: top bar Practice · Learn · Methods · Resources · Blog, search always visible, sidebar always shows where you are in the level. Never more than two clicks from home to any problem.
- **Phone**: sidebar drops below the content, tables scroll sideways, targets at least 44 px.

## Figures: how they are made (same method as the pilot)

Plot colours in `tools/plot_p01.py`: our runs blue `#1f5fa8` (mesh levels light → dark `#9ec3e6`, `#4f8fcf`, `#0f2f57`), Ghia open dark circles, Botella & Peyret orange `#d9661f` diamonds; blue/orange pair validated for colour-blind separation (ΔE 23.8 protan).

The pilot's figures are not drawn by hand or generated: they are Python (matplotlib) plots of real data.
1. Run the case (pilot: OpenFOAM ESI on 64², 128², 256² meshes, with `sampleLines` for the centrelines). Later: Fluent batch runs on the owner's PC.
2. Collect the numbers into result files (pilot: `results.json`, `key_quantities.csv`, centreline CSVs; GCI by `gci_celik2008.py`).
3. A script in `tools/` plots them against the reference CSVs: white background, light grid, blue shades for mesh levels (light → dark = coarse → fine), reference data as open circles (Ghia) or orange diamonds (Botella), axis labels with units/normalisation, a title per panel.
4. Streamlines and contours from the solved velocity field (blue = primary vortex, orange = corner eddies); mesh pictures from the actual mesh file; schematics drawn by script from the given dimensions.
5. Every figure has a numbered caption that states the finding (e.g. "Fig. P01-3. … The fine OpenFOAM solution follows the spectral values.").
6. The script, its input data and its output (SVG preferred, PNG at 2× otherwise) are committed together, so any figure can be regenerated.

No illustrative or invented plots: if there is no run data yet, the page shows a "figure pending run" placeholder.

## Tone
- Clean engineering reference with a practice workbook built in: calm, technical, readable beside Fluent or on a phone.
- Explain the decision behind every setting (options, pick, why, when otherwise).
- Tone details beyond this (person, tense, spelling variant): **TO DEFINE**. Note: the plan itself uses British spelling (discretisation, fluidised, practise).

## Units
- **TO DEFINE** (the plan does not set a unit system or number format). Tables use tabular numerals so reference values line up.

## Naming
- Problem IDs: `L<level>-P<nn>` (e.g. L1-P01); certification `CERT-<n>`.
- Problem folders: `src/content/problems/L<level>/P<nn>-<short-name>/` (e.g. `P01-lid-driven-cavity`). URLs: `/practice/l1-p01/`, `/practice/l1-p01/answer-key/`, `/solution/`, `/results/`.
- Fluent solution steps: F1, F2, …; OpenFOAM steps: O1, O2, …
- Zone names: `lid`, `walls`, … (full list **TO DEFINE**).
- Other file names inside a problem folder: **TO DEFINE**.
- Front-matter type values for all content: note, problem, video, pdf, post.

## Colour use
| Use | Colour |
|---|---|
| Primary / header and hero panels | Deep navy `#0f2f57` |
| Page ground | White `#ffffff`; sidebar `#fafbfc`; borders `#e3e7ee`; table header `#f3f5f9`; body text `#1d2433` |
| Pass-criteria box (from the pilot) | Fill `#eef8f5`, border `#9fd3c7`, title `#0f5c4d` |
| Pick column, IDs | `#c2541d` |
| Accent (actions, lid-style highlights, Pick column) | Orange `#f47230` |
| OpenFOAM content | Teal `#2a8c82` text/border, `#e9f6f4` fill (mockup's `#4fb3a9` darkened for 4.5:1 text contrast; DECISIONS #24) |
| Fluent content | Orange-red `#c4411e` text/border, `#fdf0ea` fill (DECISIONS #24) |

- Software colour coding is used consistently on tabs, boxes and badges.
- Badge states: grey (not yet), green (passed), amber (passed with a noted difference). Badges always carry text; colour is never the only signal.
- Palette validated for colour-blind separation; contrast checked in light and dark themes.

## Type
- Mockup: Inter (body and headings), JetBrains Mono (IDs, menu paths, code). The plan's options were Roboto or Inter + JetBrains Mono; final choice: Inter + JetBrains Mono (DECISIONS #24). Generous line height.

## Figure rules
- All schematics and plots drawn new; nothing copied from papers or Ansys help.
- Generated by Python scripts in `tools/`, committed; the build does not run CFD or heavy Python.
- SVG with transparent background and colours that read in light and dark mode.
- Every figure has alt text describing the finding; plot series carry markers and labels.
- Optional interactive Plotly embeds for answer-key plots.
- Owner screenshots only (none by Claude), cropped to the relevant panel, licence/account details out of frame; check Ansys Student terms before the first is published.

## Icons
- Tracks: A pencil-ruler, B grid, C play, S checklist; difficulty dots; badge-state icons. Use one open-source stroke icon set (e.g. Lucide or Material Symbols, choice **TO DEFINE**; the skeleton uses a few inline stroke SVGs and text labels); never emoji.

## Menu paths
- Rendered as keyboard-style chips: Setup › Models › Viscous.

## Data
- Reference data as CSV (one source feeds table, plot and download), plus Fluent XY files for Load File.
- Fluent meshes in ASCII for small 2D cases; larger meshes zipped to Releases. Files under 100 MB (warn at 50 MB).
