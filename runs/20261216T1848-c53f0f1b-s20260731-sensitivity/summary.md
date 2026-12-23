# Reproducibility and sensitivity (M11)

Sweep `20261216T1848-c53f0f1b-s20260731-sensitivity`. `docs/EXPERIMENTS.md` Stage 2, success metric 1.

**Verdict: pass.**

| | |
|---|---|
| (a) across the runs | pass: 0 of 3 judged creations changed label across the 5 runs at P = 400 |
| (b) across P | pass: 0 of 3 judged creations changed label across P = 200, 300, 400, 500, 600 |
| chunks whose CV exceeds 0.15 | 87.5% of 255 |
| recommendation | raise M above 5: 87.5% of chunks vary across runs by more than the calibration bound, above the 10% the book tolerates; repeat the sweep |

Passes if no creation changes label, except one that is borderline in some run or at
some P, or exempt: king_henry_vi_part_1, king_henry_vi_part_2, king_henry_vi_part_3, king_henry_viii, pericles, the_life_of_timon_of_athens.

Runs 2 to M each inject one foreign creation, as the main proposal does, so the runs differ by that text as well as by the model's own variation.

`stability.csv` holds each creation's per-run scores, mean, SD, CV and per-run labels
(a = authentic, s = suspicious); `chunk_cv.csv` every chunk's CV across the runs;
`m_check.csv` the labels from the first M runs against all of them; `p_sweep.csv`
each creation's score and label at every P. Each P is an ordinary run directory,
listed in `sensitivity.json`.
