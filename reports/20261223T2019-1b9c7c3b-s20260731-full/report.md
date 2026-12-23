# Run report: `20261223T2019-1b9c7c3b-s20260731-full`

| | |
|---|---|
| model | gemini `gemini-3.1-flash-lite` |
| M runs, chunk length P | 10, 800 words; written out several times to reach 20 chunks: a_lovers_complaint x6, a_yorkshire_tragedy x3, fair_em x2, noise_noble_spanish_soldier x2, the_life_and_death_of_lord_cromwell x2, the_merry_devil_of_edmonton x2, the_rape_of_lucrece x2, venus_and_adonis x2 |
| distance, classifier | fwed, otsu_exact |
| seed | 20260731 |
| noise injection | on: noise_fatal_dowry, noise_james_the_fourth, noise_lady_of_pleasure, noise_noble_spanish_soldier, noise_satiro_mastix, noise_utopia, noise_all_for_love, noise_defence_of_poesie, noise_duchess_of_malfi |
| code | `340a85595387` |
| calls | 15,085 (10,594 live, 4,491 from the cache) |
| tokens | 42,998,996 in, 18,294,502 out |

## The threshold

`tau` = 0.0484 by otsu_exact: 12 suspicious, 37 authentic, borderline: arden_of_feversham, fair_em, king_henry_v, king_henry_vi_part_1, king_henry_viii, locrine_mucedorus, pericles, sir_thomas_more, the_comedy_of_errors, the_merry_devil_of_edmonton.

**The bimodality check raised a flag: inspect the histogram and consider the fallback (`docs/OPEN_QUESTIONS.md` Q9).**

![Sorted scores with tau](figures/sorted_scatter.png)

![Histogram of the scores](figures/histogram.png)

## Scores

| creation | score | SD over runs | label | borderline | unreliable |
|---|---|---|---|---|---|
| The Puritan Widow | 0.0985 | 0.0292 | suspicious |  |  |
| The London Prodigal | 0.0829 | 0.0258 | suspicious |  |  |
| A Yorkshire Tragedy | 0.0807 | 0.0193 | suspicious |  |  |
| The Two Noble Kinsmen | 0.0775 | 0.0096 | suspicious |  |  |
| Sir John Oldcastle | 0.0676 | 0.0160 | suspicious |  |  |
| Thomas Lord Cromwell | 0.0647 | 0.0220 | suspicious |  |  |
| The Merry Wives of Windsor | 0.0614 | 0.0145 | suspicious |  |  |
| Pericles, Prince of Tyre | 0.0533 | 0.0217 | suspicious | yes |  |
| King Henry V | 0.0529 | 0.0114 | suspicious | yes |  |
| The Merry Devil of Edmonton | 0.0514 | 0.0135 | suspicious | yes |  |
| Arden of Feversham | 0.0506 | 0.0169 | suspicious | yes |  |
| King Henry VIII | 0.0505 | 0.0114 | suspicious | yes |  |
| Sir Thomas More | 0.0462 | 0.0124 | authentic | yes |  |
| King Henry VI, Part 1 | 0.0462 | 0.0084 | authentic | yes |  |
| Locrine / Mucedorus | 0.0450 | 0.0111 | authentic | yes |  |
| Fair Em | 0.0433 | 0.0144 | authentic | yes |  |
| The Comedy of Errors | 0.0413 | 0.0181 | authentic | yes |  |
| Coriolanus | 0.0382 | 0.0094 | authentic |  |  |
| Love's Labour's Lost | 0.0377 | 0.0082 | authentic |  |  |
| Troilus and Cressida | 0.0370 | 0.0123 | authentic |  |  |
| Much Ado about Nothing | 0.0363 | 0.0112 | authentic |  |  |
| The Taming of the Shrew | 0.0341 | 0.0129 | authentic |  |  |
| A Lover's Complaint | 0.0325 | 0.0208 | authentic |  |  |
| Timon of Athens | 0.0322 | 0.0104 | authentic |  |  |
| Measure for Measure | 0.0310 | 0.0126 | authentic |  |  |
| The Winter's Tale | 0.0301 | 0.0121 | authentic |  |  |
| Antony and Cleopatra | 0.0299 | 0.0114 | authentic |  |  |
| Othello | 0.0295 | 0.0175 | authentic |  |  |
| As You Like It | 0.0293 | 0.0190 | authentic |  |  |
| Cymbeline | 0.0290 | 0.0115 | authentic |  |  |
| The Merchant of Venice | 0.0279 | 0.0072 | authentic |  |  |
| The Two Gentlemen of Verona | 0.0277 | 0.0103 | authentic |  |  |
| Romeo and Juliet | 0.0274 | 0.0125 | authentic |  |  |
| Julius Caesar | 0.0270 | 0.0072 | authentic |  |  |
| King Lear | 0.0256 | 0.0098 | authentic |  |  |
| A Midsummer Night's Dream | 0.0242 | 0.0081 | authentic |  |  |
| The Tempest | 0.0237 | 0.0080 | authentic |  |  |
| King Edward III | 0.0234 | 0.0037 | authentic |  |  |
| Hamlet | 0.0222 | 0.0051 | authentic |  |  |
| The Rape of Lucrece | 0.0210 | 0.0035 | authentic |  |  |
| King Henry IV, Part 1 | 0.0210 | 0.0069 | authentic |  |  |
| King Richard III | 0.0206 | 0.0073 | authentic |  |  |
| King John | 0.0195 | 0.0077 | authentic |  |  |
| Venus and Adonis | 0.0186 | 0.0035 | authentic |  |  |
| King Henry VI, Part 2 | 0.0182 | 0.0076 | authentic |  |  |
| Macbeth | 0.0178 | 0.0046 | authentic |  |  |
| Titus Andronicus | 0.0172 | 0.0070 | authentic |  |  |
| King Henry VI, Part 3 | 0.0162 | 0.0068 | authentic |  |  |
| King Richard II | 0.0157 | 0.0041 | authentic |  |  |

## Success metric 1: stable labels across the runs

**fail.** 1 of 22 judged creations changed label across the 10 runs: a_lovers_complaint. Each run is thresholded on its own scores; exempt: king_henry_vi_part_1, king_henry_vi_part_2, king_henry_vi_part_3, king_henry_viii, pericles, the_life_of_timon_of_athens, and any creation borderline in some run. Per-run labels are in `stability.csv`.

## Success metric 3: agreement with the consensus cases

**fail.** 1 of 5 classified as suspicious; at least 4 are required.

| creation | co-author | score | label | correct |
|---|---|---|---|---|
| king_henry_viii | John Fletcher | 0.0505 | suspicious | yes |
| king_henry_vi_part_1 | Christopher Marlowe | 0.0462 | authentic | no |
| king_henry_vi_part_2 | Christopher Marlowe | 0.0182 | authentic | no |
| king_henry_vi_part_3 | Christopher Marlowe | 0.0162 | authentic | no |
| the_life_of_timon_of_athens | Thomas Middleton | 0.0322 | authentic | no |

## Agreement with the prior study

Volkovich, Z., & Avros, R. (2025). Comprehension of the Shakespeare authorship question through deep impostors approach. Digital Scholarship in the Humanities, 40(1). https://doi.org/10.1093/llc/fqaf009, CNN model, 15 flagged.

| | prior: suspicious | prior: authentic |
|---|---|---|
| ours: suspicious | 6 | 6 |
| ours: authentic | 9 | 28 |

Cohen's kappa: 0.237. Agreements and disagreements are both reported; the prior study is a comparison, not ground truth. Every creation is in `prior_agreement.csv`.

## The injected noise texts

Scored as a diagnostic, never part of `tau`: a foreign text should land above it.

| run | text | score | above tau |
|---|---|---|---|
| 2 | The Fatal Dowry | 0.1138 | yes |
| 3 | The Scottish History of James the Fourth | 0.0643 | yes |
| 4 | The Lady of Pleasure | 0.1260 | yes |
| 5 | The Noble Spanish Soldier | 0.0585 | yes |
| 6 | Satiro-Mastix; or, the Vntrussing of the Humorous Poet | 0.1327 | yes |
| 7 | Utopia | 0.1300 | yes |
| 8 | All for Love; Or, The World Well Lost | 0.0420 | no |
| 9 | A Defence of Poesie and Poems | 0.0351 | no |
| 10 | The Duchess of Malfi | 0.0503 | yes |

---

Generated from `runs/20261223T2019-1b9c7c3b-s20260731-full/` by `python -m mmlsa report`. Every number traces to the run's `scores.csv`, `deltas/` and `calls.jsonl` (R7).
