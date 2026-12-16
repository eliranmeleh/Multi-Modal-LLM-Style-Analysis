# Noise robustness (M14)

Run `20261216T2008-167df6c8-s20260731-noise`, against baseline `20261216T1757-ff6f0132-s20260731-full`. `docs/SPEC.md` section 7.

**Verdict: pass.** Authentic labels are stable under noise injection.

| | |
|---|---|
| measured | 0 of 34 non-borderline creations changed label (15 borderline left out) |
| passes if | no non-borderline creation changes label between the two variants |

With noise: `20261216T1757-ff6f0132-s20260731-full`. Without: `20261216T1943-8a6766d3-s20260731-full`. A creation borderline in either
run is left out of the comparison and listed in `noise.csv`, as docs/TESTING.md
section 5 specifies. The Pearson correlation of the two runs' scores is in
`noise.json`.
