---
title: Verification badges
description: What has been checked on each problem, and how.
order: 4
topics: [getting started, verification]
---

Every problem shows a row of badges. Grey means not yet, green means passed, amber means passed with a noted difference (hover the badge to read the note). Badges always carry text, so colour is never the only signal.

| Badge | Meaning | How it is earned |
|---|---|---|
| Answer key: published | Reference values come from a cited source | Source opened and values transcribed with a citation and table number |
| Fluent paths: user guide | Menu paths and labels match the 2025 R2 help | Every decision-table row linked to a help page |
| Fluent settings: script | Option lists, defaults and results checked in Fluent 2025 R2 | A batch run reproduces the answer key |
| OpenFOAM ESI: run | ESI case runs and reproduces the key | Run on a current ESI release |
| OpenFOAM Foundation: run | Foundation case runs and reproduces the key | Run on a current Foundation release |
| Practitioner results: n | Number of independent results submitted | Accepted submissions |

Answer keys never contain invented values: they come from published benchmarks or exact solutions. Our own runs only check that the instructions and files work.
