---
title: Grid convergence index (GCI)
description: Mesh study, Richardson extrapolation and GCI after Celik et al. (2008), with a worked example from L1-P01.
order: 4
topics: [verification, GCI, mesh study, Richardson extrapolation]
related: [L1-P01]
---

Take a quantity φ on three meshes with spacings $h_1 < h_2 < h_3$ and a constant ratio $r = h_2/h_1 = h_3/h_2$ (r = 2 for N = 64, 128, 256). Procedure of Celik et al., *J. Fluids Eng.* 130:078001 (2008), [doi:10.1115/1.2960953](https://doi.org/10.1115/1.2960953):

1. $\varepsilon_{21} = \varphi_2 - \varphi_1$, $\varepsilon_{32} = \varphi_3 - \varphi_2$. If $\varepsilon_{32}/\varepsilon_{21} < 0$ the convergence is oscillatory and the method must be applied with care.
2. Observed order: $p = \dfrac{\left|\ln|\varepsilon_{32}/\varepsilon_{21}|\right|}{\ln r}$. Expect about 2 for a second-order scheme.
3. Extrapolated value: $\varphi_{ext} = \dfrac{r^p \varphi_1 - \varphi_2}{r^p - 1}$.
4. Relative error $e_a = \left|\dfrac{\varphi_1 - \varphi_2}{\varphi_1}\right|$, and $GCI_{fine} = \dfrac{1.25\, e_a}{r^p - 1}$.

## Worked example (L1-P01, Re = 1000, ψmin)

φ₃ = −0.116693 (64²), φ₂ = −0.118281 (128²), φ₁ = −0.118747 (256²).

- ε₃₂/ε₂₁ = (−0.001588)/(−0.000466) = 3.405, so convergence is monotonic.
- p = ln 3.405 / ln 2 = 1.77.
- φext = (2^1.77 · (−0.118747) − (−0.118281)) / (2^1.77 − 1) = −0.118941.
- eₐ = 0.39%, GCI_fine = 0.204%.

The spectral value of Botella & Peyret (1998) is −0.1189366: the extrapolation lands within 0.004%.

## Script

`tools/gci_celik2008.py` (also inside each problem's reference-data download) does the same for a whole table:

```sh
python tools/gci_celik2008.py src/content/problems/L1/P01-lid-driven-cavity/data/key_quantities.csv
python tools/gci_celik2008.py --values -0.116693 -0.118281 -0.118747
```
