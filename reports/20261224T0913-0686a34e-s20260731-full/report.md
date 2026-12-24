# Run report: `20261224T0913-0686a34e-s20260731-full`

| | |
|---|---|
| model | gemini `gemini-3.1-flash-lite` |
| M runs, chunk length P | 20, 800 words; written out several times to reach 20 chunks: a_lovers_complaint x6, a_yorkshire_tragedy x3, fair_em x2, noise_noble_spanish_soldier x2, the_life_and_death_of_lord_cromwell x2, the_merry_devil_of_edmonton x2, the_rape_of_lucrece x2, venus_and_adonis x2 |
| distance, classifier | fwed, otsu_exact |
| seed | 20260731 |
| noise injection | on: noise_fatal_dowry, noise_james_the_fourth, noise_lady_of_pleasure, noise_noble_spanish_soldier, noise_satiro_mastix, noise_utopia, noise_all_for_love, noise_defence_of_poesie, noise_duchess_of_malfi, noise_martyrd_souldier, noise_old_couple, noise_sir_gyles_goosecappe, noise_the_rebellion, noise_two_tragedies_in_one, noise_white_devil, noise_woman_is_a_weathercock, noise_woman_killed_with_kindness, noise_wounds_of_civil_war, noise_areopagitica |
| code | `8a25ed804af2` |
| calls | 30,113 (12,027 live, 18,086 from the cache) |
| tokens | 85,631,151 in, 36,461,493 out |

## The threshold

`tau` = 0.0533 by otsu_exact: 12 suspicious, 37 authentic, borderline: arden_of_feversham, fair_em, king_henry_v, king_henry_vi_part_1, king_henry_viii, locrine_mucedorus, much_ado_about_nothing, pericles, sir_thomas_more, the_comedy_of_errors, the_merry_devil_of_edmonton, the_tragedy_of_coriolanus.

**The bimodality check raised a flag: inspect the histogram and consider the fallback (`docs/OPEN_QUESTIONS.md` Q9).**

![Every creation's score, highest first](figures/sorted_scatter.png)

*Every creation on its own row, highest score first. The dot is the mean over the runs and the line its range across them; orange creations score above `tau`. The shaded band is the borderline band, and diamonds mark the consensus cases of success metric 3.*

![How the scores are spread](figures/histogram.png)

*The scores split at `tau`, with the bimodality check written out under the plot.*

![Every creation's score in each run](figures/run_variance.png)

*Every creation's score in each run, one marker per run, in the same row order. A short line means the runs agree.*

## Scores

| creation | score | SD over runs | label | borderline | unreliable |
|---|---|---|---|---|---|
| The Puritan Widow | 0.1027 | 0.0234 | suspicious |  |  |
| The London Prodigal | 0.0937 | 0.0225 | suspicious |  |  |
| A Yorkshire Tragedy | 0.0863 | 0.0163 | suspicious |  |  |
| The Two Noble Kinsmen | 0.0805 | 0.0098 | suspicious |  |  |
| Sir John Oldcastle | 0.0730 | 0.0147 | suspicious |  |  |
| Thomas Lord Cromwell | 0.0701 | 0.0171 | suspicious |  |  |
| The Merry Wives of Windsor | 0.0691 | 0.0144 | suspicious |  |  |
| Pericles, Prince of Tyre | 0.0598 | 0.0174 | suspicious | yes |  |
| The Merry Devil of Edmonton | 0.0586 | 0.0132 | suspicious | yes |  |
| King Henry V | 0.0577 | 0.0136 | suspicious | yes |  |
| King Henry VIII | 0.0567 | 0.0118 | suspicious | yes |  |
| Arden of Feversham | 0.0560 | 0.0153 | suspicious | yes |  |
| Sir Thomas More | 0.0505 | 0.0102 | authentic | yes |  |
| The Comedy of Errors | 0.0491 | 0.0159 | authentic | yes |  |
| Fair Em | 0.0477 | 0.0123 | authentic | yes |  |
| King Henry VI, Part 1 | 0.0470 | 0.0080 | authentic | yes |  |
| Locrine / Mucedorus | 0.0457 | 0.0090 | authentic | yes |  |
| Much Ado about Nothing | 0.0454 | 0.0139 | authentic | yes |  |
| Coriolanus | 0.0453 | 0.0112 | authentic | yes |  |
| Troilus and Cressida | 0.0432 | 0.0115 | authentic |  |  |
| Love's Labour's Lost | 0.0425 | 0.0082 | authentic |  |  |
| The Taming of the Shrew | 0.0409 | 0.0119 | authentic |  |  |
| Measure for Measure | 0.0401 | 0.0144 | authentic |  |  |
| The Winter's Tale | 0.0383 | 0.0135 | authentic |  |  |
| Antony and Cleopatra | 0.0374 | 0.0114 | authentic |  |  |
| A Lover's Complaint | 0.0371 | 0.0191 | authentic |  |  |
| Othello | 0.0364 | 0.0157 | authentic |  |  |
| Cymbeline | 0.0362 | 0.0125 | authentic |  |  |
| King Lear | 0.0355 | 0.0147 | authentic |  |  |
| As You Like It | 0.0350 | 0.0146 | authentic |  |  |
| Timon of Athens | 0.0344 | 0.0088 | authentic |  |  |
| The Two Gentlemen of Verona | 0.0342 | 0.0108 | authentic |  |  |
| The Merchant of Venice | 0.0323 | 0.0076 | authentic |  |  |
| Julius Caesar | 0.0314 | 0.0080 | authentic |  |  |
| The Tempest | 0.0283 | 0.0090 | authentic |  |  |
| A Midsummer Night's Dream | 0.0269 | 0.0065 | authentic |  |  |
| Hamlet | 0.0249 | 0.0057 | authentic |  |  |
| King Edward III | 0.0243 | 0.0035 | authentic |  |  |
| Romeo and Juliet | 0.0242 | 0.0094 | authentic |  |  |
| King Henry IV, Part 1 | 0.0239 | 0.0063 | authentic |  |  |
| King Richard III | 0.0237 | 0.0067 | authentic |  |  |
| King John | 0.0231 | 0.0072 | authentic |  |  |
| King Henry VI, Part 2 | 0.0213 | 0.0078 | authentic |  |  |
| The Rape of Lucrece | 0.0211 | 0.0043 | authentic |  |  |
| Macbeth | 0.0205 | 0.0055 | authentic |  |  |
| Venus and Adonis | 0.0201 | 0.0035 | authentic |  |  |
| King Henry VI, Part 3 | 0.0194 | 0.0064 | authentic |  |  |
| Titus Andronicus | 0.0194 | 0.0059 | authentic |  |  |
| King Richard II | 0.0181 | 0.0042 | authentic |  |  |

## Success metric 1: stable labels across the runs

**fail.** 1 of 19 judged creations changed label across the 20 runs: a_lovers_complaint. Each run is thresholded on its own scores; exempt: king_henry_vi_part_1, king_henry_vi_part_2, king_henry_vi_part_3, king_henry_viii, pericles, the_life_of_timon_of_athens, and any creation borderline in some run. Per-run labels are in `stability.csv`.

## Success metric 3: agreement with the consensus cases

**fail.** 1 of 5 classified as suspicious; at least 4 are required.

| creation | co-author | score | label | correct |
|---|---|---|---|---|
| king_henry_viii | John Fletcher | 0.0567 | suspicious | yes |
| king_henry_vi_part_1 | Christopher Marlowe | 0.0470 | authentic | no |
| king_henry_vi_part_2 | Christopher Marlowe | 0.0213 | authentic | no |
| king_henry_vi_part_3 | Christopher Marlowe | 0.0194 | authentic | no |
| the_life_of_timon_of_athens | Thomas Middleton | 0.0344 | authentic | no |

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
| 10 | The Duchess of Malfi | 0.0503 | no |
| 11 | The Martyr'd Souldier | 0.0934 | yes |
| 12 | The Old Couple | 0.0746 | yes |
| 13 | Sir Gyles Goosecappe, Knight | 0.0988 | yes |
| 14 | The Rebellion | 0.0773 | yes |
| 15 | Two Lamentable Tragedies | 0.0583 | yes |
| 16 | The White Devil | 0.0621 | yes |
| 17 | A Woman Is a Weathercock | 0.0959 | yes |
| 18 | A Woman Killed with Kindness | 0.0711 | yes |
| 19 | The Wounds of Civil War | 0.0285 | no |
| 20 | Areopagitica | 0.0104 | no |

---

Generated from `runs/20261224T0913-0686a34e-s20260731-full/` by `python -m mmlsa report`. Every number traces to the run's `scores.csv`, `deltas/` and `calls.jsonl` (R7).
