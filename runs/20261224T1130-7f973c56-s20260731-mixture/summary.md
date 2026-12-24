# Synthetic mixture (M14)

Run `20261224T1130-7f973c56-s20260731-mixture`, against baseline `20261216T1757-ff6f0132-s20260731-full`. `docs/SPEC.md` section 7.

**Verdict: fail.** At least one splice was missed or not located; see mixture.csv.

| | |
|---|---|
| measured | 0 of 3 spliced creations above tau = 0.0487; delta peak at the splice in 1 of 3 |
| passes if | every spliced creation is above tau, and its per-chunk delta peaks within 1 chunk(s) of the splice |

Each spliced creation is an authentic creation of the baseline with one passage
of a mixture source in place of as many of its own words. It is scored under the
baseline's profiles against the baseline's tau and is never part of either.
`mixture.csv` has one row per spliced creation, `mixture_chunks.csv` every chunk's
mean delta, and `splices.json` where each passage went.
