# CFD Learning

Fluent and OpenFOAM practice problems with published answer keys and step-by-step, reasoned solutions.
By **MWI · Master Worthy Initiatives**. Built for my own practice first, shared because it might help others too.

- Site: static [Astro](https://astro.build) site, deployed to GitHub Pages by `.github/workflows/deploy.yml`.
- Project plan, decisions and handoff log: [`project/`](project/) (start with `project/HANDOFF.md`).

## Run it locally

```sh
npm install
npm run dev        # http://localhost:4321/cfd-learning/  (search shows a note: the index is built by `npm run build`)
npm run build      # astro build + Pagefind index into dist/
npm run preview    # serve dist/ at http://localhost:4321/cfd-learning/
```

Node 22 or newer. Python 3 with matplotlib for the figure scripts.

## Checks

```sh
node tools/check-data.mjs            # CSVs load, downloads exist, file sizes
python tools/gci_celik2008.py src/content/problems/L1/P01-lid-driven-cavity/data/key_quantities.csv
npm run build && node tools/check-links.mjs dist
```

## Layout

```
astro.config.mjs          site config (base path from BASE_PATH, default /cfd-learning)
src/content.config.ts     front-matter schemas for problems, answer keys, solutions, results, pages, blog
src/content/problems/L1/P01-lid-driven-cavity/
    index.md              question page        answer-key.mdx   answer key tab
    solution.mdx          solution tab         results/*.yaml   practitioner results
    data/*.csv            reference + run data fig/*.svg        figures made by tools/plot_p01.py
src/content/{start,learn,methods,resources,about,blog}/   shared pages and notes (one Markdown file = one page)
src/components/  src/layouts/  src/pages/  src/scripts/  src/styles/
public/files/L1-P01/      downloads, built by tools/make_downloads.py from cases/
cases/L1-P01/             master copies: geometry, Fluent meshes, OpenFOAM ESI + Foundation cases, Fluent XY files
tools/                    figure scripts, GCI, download builder, data and link checks
```

## Adding a problem

1. Copy `src/content/problems/L1/P01-lid-driven-cavity/` to `L<level>/P<nn>-<name>/` and follow `project/01-page-template.md`.
2. Put master files in `cases/<ID>/`, add the problem to `tools/make_downloads.py`, run it.
3. Add a figure script in `tools/` that plots only real data.
4. `npm run build` validates the front matter; the problem appears in the browser, sidebar and home page automatically.

## Content rules

Answer keys only from opened, cited sources. Fluent labels from the 2025 R2 help, each linked (unconfirmed rows say **check**). No Ansys or paper material reproduced. Figures only from real run data.
