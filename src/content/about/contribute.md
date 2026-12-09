---
title: Contribute a result
description: Add your practice run to a problem's Results tab.
order: 2
topics: [about, results]
---

Practised a problem? Your numbers help, even (especially) when they are outside the pass band with a known cause.

A result is a small YAML file in the problem's `results/` folder:

```yaml
problem: L1-P01
contributor: "Your name or handle"
date: 2027-01-15
software: "Fluent 2025 R2 Student"    # or "OpenFOAM v2606", "OpenFOAM 14"
track: C                               # A, B, C or S
mesh: "128x128 uniform"
values:
  Re1000_u_min: -0.3852
  Re1000_psi_min: -0.1180
deviation_from_key: "max |du| 0.006, inside band"
first_attempt_issue: "Forgot to assign the new material to the cell zone"
time_spent: "2 h"
```

For now, open an issue on the GitHub repository with these fields (an issue form is planned for the public launch), and the result is added to the problem's table. Screenshots: your own only, cropped to the relevant panel, with licence and account details out of frame.
