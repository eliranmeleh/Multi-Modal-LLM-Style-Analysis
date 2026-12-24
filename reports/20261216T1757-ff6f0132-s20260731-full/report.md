# Run report: `20261216T1757-ff6f0132-s20260731-full`

| | |
|---|---|
| model | gemini `gemini-3.1-flash-lite` |
| M runs, chunk length P | 3, 400 words |
| distance, classifier | fwed, otsu_exact |
| seed | 20260731 |
| noise injection | on: noise_fatal_dowry, noise_james_the_fourth |
| code | `b5defab1cee5` |
| calls | 8,179 (8,179 live, 0 from the cache) |
| tokens | 14,924,801 in, 5,040,930 out |

## The threshold

`tau` = 0.0487 by otsu_exact: 9 suspicious, 40 authentic, borderline: arden_of_feversham, fair_em, king_henry_v, king_henry_vi_part_1, king_henry_viii, locrine_mucedorus, pericles, sir_thomas_more, the_history_of_troilus_and_cressida, the_merry_devil_of_edmonton.

**The bimodality check raised a flag: inspect the histogram and consider the fallback (`docs/OPEN_QUESTIONS.md` Q9).**

![Every creation's score, highest first](figures/sorted_scatter.png)

*Every creation on its own row, highest score first. The dot is the mean over the runs and the line its range across them; orange creations score above `tau`. The shaded band is the borderline band, and diamonds mark the consensus cases of success metric 3.*

![How the scores are spread](figures/histogram.png)

*The scores split at `tau`, with the bimodality check written out under the plot.*

![Every creation's score in each run](figures/run_variance.png)

*Every creation's score in each run, one marker shape per run, in the same row order. A short line means the runs agree.*

## Scores

| creation | score | SD over runs | label | borderline | unreliable |
|---|---|---|---|---|---|
| The London Prodigal | 0.0867 | 0.0338 | suspicious |  |  |
| The Puritan Widow | 0.0864 | 0.0258 | suspicious |  |  |
| A Yorkshire Tragedy | 0.0845 | 0.0197 | suspicious |  |  |
| The Two Noble Kinsmen | 0.0703 | 0.0155 | suspicious |  |  |
| Sir John Oldcastle | 0.0660 | 0.0250 | suspicious |  |  |
| Thomas Lord Cromwell | 0.0636 | 0.0225 | suspicious |  |  |
| The Merry Wives of Windsor | 0.0634 | 0.0169 | suspicious |  |  |
| The Merry Devil of Edmonton | 0.0562 | 0.0146 | suspicious | yes |  |
| King Henry VIII | 0.0518 | 0.0130 | suspicious | yes |  |
| Troilus and Cressida | 0.0456 | 0.0127 | authentic | yes |  |
| Sir Thomas More | 0.0449 | 0.0095 | authentic | yes |  |
| King Henry VI, Part 1 | 0.0440 | 0.0092 | authentic | yes |  |
| King Henry V | 0.0428 | 0.0022 | authentic | yes |  |
| Locrine / Mucedorus | 0.0425 | 0.0130 | authentic | yes |  |
| Arden of Feversham | 0.0424 | 0.0228 | authentic | yes |  |
| Fair Em | 0.0415 | 0.0203 | authentic | yes |  |
| Pericles, Prince of Tyre | 0.0398 | 0.0164 | authentic | yes |  |
| Coriolanus | 0.0383 | 0.0126 | authentic |  |  |
| The Comedy of Errors | 0.0342 | 0.0215 | authentic |  |  |
| Much Ado about Nothing | 0.0339 | 0.0104 | authentic |  |  |
| Measure for Measure | 0.0338 | 0.0148 | authentic |  |  |
| Timon of Athens | 0.0331 | 0.0080 | authentic |  |  |
| Macbeth | 0.0327 | 0.0111 | authentic |  |  |
| As You Like It | 0.0323 | 0.0134 | authentic |  |  |
| The Merchant of Venice | 0.0320 | 0.0133 | authentic |  |  |
| Love's Labour's Lost | 0.0317 | 0.0107 | authentic |  |  |
| The Taming of the Shrew | 0.0310 | 0.0130 | authentic |  |  |
| The Winter's Tale | 0.0302 | 0.0144 | authentic |  |  |
| Julius Caesar | 0.0292 | 0.0110 | authentic |  |  |
| A Midsummer Night's Dream | 0.0290 | 0.0095 | authentic |  |  |
| Antony and Cleopatra | 0.0290 | 0.0141 | authentic |  |  |
| The Two Gentlemen of Verona | 0.0277 | 0.0130 | authentic |  |  |
| Cymbeline | 0.0276 | 0.0102 | authentic |  |  |
| Othello | 0.0262 | 0.0095 | authentic |  |  |
| The Tempest | 0.0254 | 0.0067 | authentic |  |  |
| King Edward III | 0.0247 | 0.0048 | authentic |  |  |
| King Henry VI, Part 2 | 0.0242 | 0.0079 | authentic |  |  |
| King Richard II | 0.0241 | 0.0040 | authentic |  |  |
| King Lear | 0.0227 | 0.0090 | authentic |  |  |
| King John | 0.0222 | 0.0089 | authentic |  |  |
| Venus and Adonis | 0.0220 | 0.0048 | authentic |  |  |
| King Henry VI, Part 3 | 0.0216 | 0.0115 | authentic |  |  |
| Hamlet | 0.0215 | 0.0062 | authentic |  |  |
| King Henry IV, Part 1 | 0.0212 | 0.0049 | authentic |  |  |
| A Lover's Complaint | 0.0206 | 0.0081 | authentic |  |  |
| King Richard III | 0.0205 | 0.0048 | authentic |  |  |
| Titus Andronicus | 0.0187 | 0.0066 | authentic |  |  |
| The Rape of Lucrece | 0.0175 | 0.0023 | authentic |  |  |
| Romeo and Juliet | 0.0157 | 0.0043 | authentic |  |  |

## Success metric 1: stable labels across the runs

**pass.** 0 of 30 judged creations changed label across the 3 runs. Each run is thresholded on its own scores; exempt: king_henry_vi_part_1, king_henry_vi_part_2, king_henry_vi_part_3, king_henry_viii, pericles, the_life_of_timon_of_athens, and any creation borderline in some run. Per-run labels are in `stability.csv`.

## Success metric 3: agreement with the consensus cases

**fail.** 1 of 5 classified as suspicious; at least 4 are required.

| creation | co-author | score | label | correct |
|---|---|---|---|---|
| king_henry_viii | John Fletcher | 0.0518 | suspicious | yes |
| king_henry_vi_part_1 | Christopher Marlowe | 0.0440 | authentic | no |
| king_henry_vi_part_2 | Christopher Marlowe | 0.0242 | authentic | no |
| king_henry_vi_part_3 | Christopher Marlowe | 0.0216 | authentic | no |
| the_life_of_timon_of_athens | Thomas Middleton | 0.0331 | authentic | no |

## Agreement with the prior study

Volkovich, Z., & Avros, R. (2025). Comprehension of the Shakespeare authorship question through deep impostors approach. Digital Scholarship in the Humanities, 40(1). https://doi.org/10.1093/llc/fqaf009, CNN model, 15 flagged.

| | prior: suspicious | prior: authentic |
|---|---|---|
| ours: suspicious | 4 | 5 |
| ours: authentic | 11 | 29 |

Cohen's kappa: 0.135. Agreements and disagreements are both reported; the prior study is a comparison, not ground truth. Every creation is in `prior_agreement.csv`.

## The injected noise texts

Scored as a diagnostic, never part of `tau`: a foreign text should land above it.

| run | text | score | above tau |
|---|---|---|---|
| 2 | The Fatal Dowry | 0.1162 | yes |
| 3 | The Scottish History of James the Fourth | 0.0740 | yes |

## Experiments on this run

| experiment | run | verdict | measured |
|---|---|---|---|
| control | `20261216T1839-ff6f0132-s20260731-full` | pass | 300 paired chunks, mean delta A - B -0.0458, one-sided p 0.0000, d_z -0.47 |
| calibration | `20261216T1841-ff6f0132-s20260731-calibration` | pass | 99 of 100 chunks (99.0%) have CV <= 0.15 |

---

Generated from `runs/20261216T1757-ff6f0132-s20260731-full/` by `python -m mmlsa report`. Every number traces to the run's `scores.csv`, `deltas/` and `calls.jsonl` (R7).
