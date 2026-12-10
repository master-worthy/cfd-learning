---
title: About
description: What CFD Learning is, who makes it, and the rules it follows.
order: 1
topics: [about]
---

**CFD Learning** is a free practice site for computational fluid dynamics, made by **MWI · Master Worthy Initiatives**.

It started as my own practice workbook: well-posed problems, answer keys I can trust, and solutions that say *why* each setting is what it is. It's public because other students and early-career engineers might find it useful too. No accounts, no ads, nothing tracked.

## The rules it follows

- Answer keys come only from published sources that were actually opened, cited with DOI and table number. No invented reference values.
- Fluent labels and menu paths come from the Fluent 2025 R2 help, each linked; anything unconfirmed is marked **check**.
- No copyrighted Ansys or paper material is reproduced: no help screenshots or text, no copied figures.
- Figures are plots of real run data, made by scripts committed with the site. If there is no data yet, the page says "figure pending run".
- Question pages never show answers.

## How it is built

A static [Astro](https://astro.build) site on GitHub Pages. Content is Markdown with front matter, so adding a problem means adding a folder. The source, including the project's plan and decision log, lives in the repository.

- [Contribute a result](contribute/)
