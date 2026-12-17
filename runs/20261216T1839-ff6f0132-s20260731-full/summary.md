# Control experiment (M13)

Run `20261216T1839-ff6f0132-s20260731-full`. Success metric 2 of `docs/SPEC.md` section 6.

**Verdict: pass.** Mode A is significantly lower (two-sided p = 6.27e-15 < 0.05). Decided by the two-sided p-value at alpha = 0.05.

| | |
|---|---|
| pairs | 300 of 300 sampled chunks |
| left out | Mode A failed 0, Mode B failed 0 |
| mean delta, Mode A (profile) | 0.0292 |
| mean delta, Mode B (generic) | 0.0750 |
| mean difference A - B | -0.0458 |
| 95% confidence interval (two-sided) | -0.0567 to -0.0348 |
| t, df | -8.220, 299 |
| p, two-sided | 0.000000 |
| p, one-sided (A lower) | 0.000000 |
| Cohen's d (paired, d_z) | -0.475 |
| Wilcoxon p, two-sided | 0.000000 |
| Wilcoxon p, one-sided | 0.000000 |
| achieved power | 1.000 |

## How to read this

A negative difference means the profile left less to rewrite than the generic
instruction did, which is what the method needs. A pass says the profile contributes
beyond the model's memorized idea of the author. A fail is reported, not buried: it
would mean the method rides on that prior, and the book's fallback is a held-out
non-canonical corpus (`docs/EXPERIMENTS.md` Stage 5).

The power is post hoc, at the observed effect. `pairs.csv` holds every chunk's two
deltas, and `rewrites/` both arms' texts.
