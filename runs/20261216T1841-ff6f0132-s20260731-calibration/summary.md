# Calibration (M14)

Run `20261216T1841-ff6f0132-s20260731-calibration`, against baseline `20261216T1757-ff6f0132-s20260731-full`. `docs/SPEC.md` section 7.

**Verdict: pass.** The deltas are stable across repeats on the large majority of chunks.

| | |
|---|---|
| measured | 99 of 100 chunks (99.0%) have CV <= 0.15 |
| passes if | at least 90% of chunks have CV <= 0.15 |

Each sampled chunk was rewritten under the baseline's run 1 profile, all else
constant. `calibration.csv` holds every chunk's deltas and CV, and
`rewrites/repeat_<r>.jsonl` the texts. Repeat 1 is the baseline's own answer, from
the cache.
