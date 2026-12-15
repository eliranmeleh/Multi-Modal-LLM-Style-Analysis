# Run report: `20261215T1019-3e835e18-s20260731-full`

| | |
|---|---|
| model | gemini `gemini-3.1-flash-lite` |
| M runs, chunk length P | 3, 400 words |
| distance, classifier | fwed, otsu_exact |
| seed | 20260731 |
| noise injection | on: noise_fatal_dowry, noise_james_the_fourth |
| code | `2f3fe70580bd` |
| calls | 8,371 (8,370 live, 1 from the cache) |
| tokens | 14,240,714 in, 5,148,948 out |

## The threshold

`tau` = 0.0805 by otsu_exact: 9 suspicious, 40 authentic, borderline: king_henry_viii, the_life_and_death_of_lord_cromwell, the_merry_devil_of_edmonton.

The bimodality check raised no flag.

![Sorted scores with tau](figures/sorted_scatter.png)

![Histogram of the scores](figures/histogram.png)

## Scores

| creation | score | SD over runs | label | borderline | unreliable |
|---|---|---|---|---|---|
| The London Prodigal | 0.1319 | 0.0359 | suspicious |  |  |
| The Puritan Widow | 0.1251 | 0.0153 | suspicious |  |  |
| A Yorkshire Tragedy | 0.1178 | 0.0235 | suspicious |  |  |
| The Two Noble Kinsmen | 0.1005 | 0.0141 | suspicious |  |  |
| Arden of Feversham | 0.0969 | 0.0219 | suspicious |  |  |
| The Merry Wives of Windsor | 0.0940 | 0.0125 | suspicious |  |  |
| Sir John Oldcastle | 0.0933 | 0.0259 | suspicious |  |  |
| The Merry Devil of Edmonton | 0.0897 | 0.0203 | suspicious | yes |  |
| Thomas Lord Cromwell | 0.0894 | 0.0248 | suspicious | yes |  |
| King Henry VIII | 0.0716 | 0.0158 | authentic | yes |  |
| Sir Thomas More | 0.0667 | 0.0138 | authentic |  |  |
| Pericles, Prince of Tyre | 0.0612 | 0.0189 | authentic |  |  |
| Troilus and Cressida | 0.0611 | 0.0118 | authentic |  |  |
| Fair Em | 0.0593 | 0.0189 | authentic |  |  |
| Coriolanus | 0.0586 | 0.0157 | authentic |  |  |
| Locrine / Mucedorus | 0.0565 | 0.0180 | authentic |  |  |
| The Comedy of Errors | 0.0556 | 0.0231 | authentic |  |  |
| King Henry V | 0.0554 | 0.0106 | authentic |  |  |
| The Taming of the Shrew | 0.0542 | 0.0147 | authentic |  |  |
| The Winter's Tale | 0.0520 | 0.0149 | authentic |  |  |
| King Henry VI, Part 1 | 0.0516 | 0.0074 | authentic |  |  |
| Much Ado about Nothing | 0.0511 | 0.0149 | authentic |  |  |
| Measure for Measure | 0.0506 | 0.0110 | authentic |  |  |
| The Two Gentlemen of Verona | 0.0472 | 0.0118 | authentic |  |  |
| Antony and Cleopatra | 0.0453 | 0.0065 | authentic |  |  |
| Julius Caesar | 0.0448 | 0.0094 | authentic |  |  |
| Love's Labour's Lost | 0.0448 | 0.0102 | authentic |  |  |
| The Merchant of Venice | 0.0441 | 0.0101 | authentic |  |  |
| Cymbeline | 0.0437 | 0.0109 | authentic |  |  |
| As You Like It | 0.0432 | 0.0119 | authentic |  |  |
| Timon of Athens | 0.0423 | 0.0096 | authentic |  |  |
| A Midsummer Night's Dream | 0.0419 | 0.0100 | authentic |  |  |
| Macbeth | 0.0398 | 0.0128 | authentic |  |  |
| Othello | 0.0396 | 0.0115 | authentic |  |  |
| The Tempest | 0.0394 | 0.0068 | authentic |  |  |
| A Lover's Complaint | 0.0351 | 0.0110 | authentic |  |  |
| King Lear | 0.0346 | 0.0076 | authentic |  |  |
| King Henry VI, Part 2 | 0.0342 | 0.0144 | authentic |  |  |
| King Henry IV, Part 1 | 0.0341 | 0.0094 | authentic |  |  |
| King Edward III | 0.0327 | 0.0066 | authentic |  |  |
| Hamlet | 0.0325 | 0.0057 | authentic |  |  |
| King John | 0.0322 | 0.0072 | authentic |  |  |
| King Richard III | 0.0312 | 0.0098 | authentic |  |  |
| Venus and Adonis | 0.0291 | 0.0079 | authentic |  |  |
| King Henry VI, Part 3 | 0.0288 | 0.0083 | authentic |  |  |
| King Richard II | 0.0270 | 0.0015 | authentic |  |  |
| The Rape of Lucrece | 0.0270 | 0.0010 | authentic |  |  |
| Romeo and Juliet | 0.0241 | 0.0097 | authentic |  |  |
| Titus Andronicus | 0.0216 | 0.0037 | authentic |  |  |

## Success metric 1: stable labels across the runs

**pass.** 0 of 35 judged creations changed label across the 3 runs. Each run is thresholded on its own scores; exempt: king_henry_vi_part_1, king_henry_vi_part_2, king_henry_vi_part_3, king_henry_viii, pericles, the_life_of_timon_of_athens, and any creation borderline in some run. Per-run labels are in `stability.csv`.

## Success metric 3: agreement with the consensus cases

**fail.** 0 of 5 classified as suspicious; at least 4 are required.

| creation | co-author | score | label | correct |
|---|---|---|---|---|
| king_henry_viii | John Fletcher | 0.0716 | authentic | no |
| king_henry_vi_part_1 | Christopher Marlowe | 0.0516 | authentic | no |
| king_henry_vi_part_2 | Christopher Marlowe | 0.0342 | authentic | no |
| king_henry_vi_part_3 | Christopher Marlowe | 0.0288 | authentic | no |
| the_life_of_timon_of_athens | Thomas Middleton | 0.0423 | authentic | no |

## Agreement with the prior study

Volkovich, Z., & Avros, R. (2025). Comprehension of the Shakespeare authorship question through deep impostors approach. Digital Scholarship in the Humanities, 40(1). https://doi.org/10.1093/llc/fqaf009, CNN model, 15 flagged.

| | prior: suspicious | prior: authentic |
|---|---|---|
| ours: suspicious | 5 | 4 |
| ours: authentic | 10 | 30 |

Cohen's kappa: 0.243. Agreements and disagreements are both reported; the prior study is a comparison, not ground truth. Every creation is in `prior_agreement.csv`.

## The injected noise texts

Scored as a diagnostic, never part of `tau`: a foreign text should land above it.

| run | text | score | above tau |
|---|---|---|---|
| 2 | The Fatal Dowry | 0.2192 | yes |
| 3 | The Scottish History of James the Fourth | 0.0874 | yes |

---

Generated from `runs/20261215T1019-3e835e18-s20260731-full/` by `python -m mmlsa report`. Every number traces to the run's `scores.csv`, `deltas/` and `calls.jsonl` (R7).
