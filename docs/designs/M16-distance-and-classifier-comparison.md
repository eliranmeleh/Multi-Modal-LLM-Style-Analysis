# M16 / E7: comparing style distances and classifiers on recorded rewrites

Design for issue #59. Reviewed by both of us on 2026-12-15 (#61); the points of that review are folded in below.

## 1. Why

Book A (section 4.6.3) and `docs/SPEC.md` present FWED and Otsu as one option among several:
"one of a family" of distances (S6), and "one illustrated option, not the committed classifier" (S7).
Phase B is to "compare them empirically and report which separates best" (`docs/PLAN.md` M16). Book A
section 2.3 says the project "deliberately takes a multi-modal view of style", with the edit-distance
metric "alongside frequency-vector and signal-based distances".

The comparison makes **no model call**. A finished run already holds every chunk and every rewrite,
so each distance is computed on the same texts, and each classifier is applied to the same scores.

## 2. Input

One finished run, the baseline, given by its run id. The comparison of record uses the run of record
as repeated on the cleaned corpus (#57, #62); until it exists, the design is built and tested on the
mini corpus and the F-16 pilot. From its directory the experiment reads:

- `config.snapshot.yaml`: the function-word list, the borderline band, the seed, `M`, and the noise
  creations;
- `chunks/<creation>.jsonl`: the original chunks;
- `rewrites/run_<i>/<creation>.jsonl`: the rewrites of each run `i = 1..M`, with their status.

Only rewrites with status `ok` are scored, as in the run itself. A failed chunk stays out of every
distance, so all distances are computed on exactly the same chunks.

## 3. The distances

Each distance takes an original chunk `c` and its rewrite `r` and returns a value in `[0, 1]`. All of
them use the run's tokenizer (`distance/tokenize.py`) and its function-word list `FW` (127 entries).
All of them must satisfy, and are tested for: `d(x, x) = 0`, `d(c, r) = d(r, c)`, and
`0 <= d <= 1`. Two empty inputs give 0 and are marked degenerate, as FWED does.

| Name | Definition |
|---|---|
| `fwed` | Exists. The edit distance between the function-word sequences, divided by the longer one. |
| `fw_freq_cosine` | `1 - cos(n(c), n(r))`, where `n(x)` counts each of the 127 function words in `x`. If only one of the two vectors is zero, the distance is 1. |
| `fw_freq_manhattan` | `0.5 * sum over w in FW of |f_c(w) - f_r(w)|`, where `f_x(w)` is `w`'s share of `x`'s function words. This is the total-variation distance, which lies in `[0, 1]`. If only one side has no function words, the distance is 1, as for the cosine. It is related to Burrows's Delta, but it uses no z-scores over the corpus. |
| `signal` | Our own definition, recorded as such (#59 point 1). Leave out every token that is only digits (`signal_skip_numbers`, on by default since 2026-12-24, #84: a printed line number is layout, and a rewrite drops it). Cut the remaining tokens of `x` into consecutive windows of `w` tokens, with `signal.window: 20` by default, the last window possibly shorter. Each window gives one number, the share of its tokens that are function words, so `x` becomes the sequence `s(x)`. The distance is the minimal dynamic-time-warping cost between `s(c)` and `s(r)`, with cost `|a - b|` per step, divided by `max(len(s(c)), len(s(r)))`. A monotone path of that length always exists and each step costs at most 1, so the value lies in `[0, 1]`; it is deterministic and symmetric. A text with one window is a sequence of one value. The last, shorter window is kept as it is, as I6 keeps the last chunk. |

The two frequency distances ignore word order. `signal` measures how function words are spread along
the passage, its rhythm. FWED measures which words changed and where.

**Combination.** For each distance, its 49 per-creation scores are min–max normalized to `[0, 1]`
over the 49 creations only. The noise creations are mapped with the same transform, even where that
puts them above 1, so that one noise text cannot set the scale. A distance flat across the 49 maps every creation to 0, so it contributes 0 to the combination. The combined score of a creation is the mean of its normalized scores.
It is computed per creation, not per chunk, because the distances have different scales.

The three new distances are registered in `distance/registry.py`. A normal run can then select
any of them with `distance.name` too, and nothing in the pipeline changes.

## 4. From chunks to creations

For every distance, Step 5 is applied exactly as in the run (`pipeline/score.py`: `aggregate_run`, then
`aggregate_creation`): the mean over a creation's chunks in each run, then the mean over the `M` runs.
The noise creations are scored but kept out of every threshold, as in the run.

## 5. The classifiers

Each classifier takes the 49 final scores of one distance and returns `tau`. A score above `tau` is
suspicious. Every classifier returns a `tau`, so the borderline band and the comparison with the run's
own threshold work the same way for all of them.

| Name | Definition |
|---|---|
| `otsu` | Exists (`otsu_exact`). |
| `gmm` | Exists (`gmm_2`), the fallback named in S7. |
| `kmedoids` | Two clusters, solved exactly. Sort the scores. For every split into a lower and an upper group, the cost is the sum of absolute deviations of each group from its median. Take the split with the lowest cost, and set `tau` at the middle of its gap. No new dependency is needed. |
| `isolation_forest` | `sklearn.ensemble.IsolationForest(contamination="auto", random_state=seed)` on the scores: the offset is −0.5, as in the original paper, so no share is set in advance. Only an outlier above the median is suspicious; an unusually low score is not. `tau` is the midpoint between the lowest score flagged above the median and the highest score below it, so every score above `tau` is suspicious, even one the forest did not flag; `monotone` records whether the forest's flags were already exactly the scores above `tau`. If nothing is flagged, `tau` is the highest score and nothing is suspicious. |
| `isolation_forest_fixed` | The same with `contamination = experiment.metrics.contamination`, default 0.3, from Book A's "about 30 per cent". It is reported as a variant: it is told in advance how many creations to flag, so its `n_suspicious` cannot be compared with the others'. |

The borderline band of the run (`classify.borderline_band`) is applied in the same way to every
classifier.

## 6. What is measured

The output has one row for each pair of distance and classifier, with these columns:

- `n_suspicious`, and the suspicious creations themselves;
- `consensus`: how many of the five consensus cases are suspicious (`reporting/report.py`,
  `consensus_agreement`; success metric 3);
- `kappa`: Cohen's kappa against Table 7's fifteen (`prior_agreement`);
- `separability`: Otsu's ratio of between-class to total variance on that distance's scores. It
  belongs to the distance, so it is the same for every classifier;
- `unstable`: the number of creations, outside the exempt set, whose label differs between the `M`
  runs when each run is classified on its own scores, as in Stage 2 (`stability_rows` in
  `experiments/sensitivity.py`);
- `noise_above_tau`: how many of the noise creations score above `tau`. It is a diagnostic: a
  working pipeline places them above;
- `n_flagged` and `monotone`, for the two Isolation Forests only: how many scores above the median
  the forest itself flagged, and whether those were exactly the scores above `tau` (section 5).
  Where `monotone` is false, `n_suspicious` is larger than `n_flagged`.

## 7. Choosing the best

Decided in #61, before any result was read. The table is sorted by option (a)
in every case: first `consensus`, then `separability`, then fewest `unstable`. `kappa` is reported
but never used to sort. Option (a) was agreed in #61, so the summary also names the winner, never `isolation_forest_fixed`, which is a variant (section 5). Choosing it by `consensus` uses the
five known cases, so the winner's success metric 3 is no longer an independent test (the argument of
Q25 (b)). The summary says so, and success metric 3 remains the one measured on the specified method,
`fwed` with `otsu`.

`separability` belongs to the distance (section 6), so it cannot order the classifiers of one
distance. Among rows with the same `consensus`, which are common with only five cases, the rule
therefore picks the distance first, and `unstable` then picks the classifier. The summary says how
to read the column.

## 8. Command and output

```bash
python -m mmlsa experiment metrics --config configs/full.yaml --baseline <RUN_ID>
```

The command makes no call and needs no key, so it has no `--yes`. It writes a new run directory,
`runs/<UTC date>T<HHMM>-<config hash>-s<seed>-metrics/`, named by `build_run_id` with the tag
`metrics` like the validation checks, which is never overwritten (R9):

- `comparison.csv`: the rows of section 6;
- `scores.csv`: each creation's final score under every distance, including the combined one;
- `summary.md`: the sorted table and how to read it;
- `config.snapshot.yaml` and `manifest.json`, as in every run.

**Config** (`configs/default.yaml`, under `experiment.metrics`): `distances` (default all five,
combined included), `classifiers` (default all five, the fixed Isolation Forest included), `signal_window: 20`, `signal_skip_numbers: true` (added 2026-12-24, #84: a token that is only digits is left out of the windows), `contamination: 0.3`.

## 9. Tests

- **Unit, exact values.** For each new distance, two or three hand-computed examples. For instance,
  `c = "the cat and the dog"` against `r = "a cat and a dog"` under each distance. Also the
  degenerate cases: both empty, one empty.
- **Unit, properties** (hypothesis): identity, symmetry and range for every distance, over random
  token sequences drawn from the function-word list and from other words.
- **Unit, classifiers.** `kmedoids` on small arrays whose best split is known. `isolation_forest`
  gives the same `tau` twice for the same seed, never marks a low outlier as suspicious, and sets `tau`
  at the midpoint defined in section 5, including the case where nothing is flagged.
- **Integration.** On the three-text mini corpus with the fake provider: a run, then `experiment
  metrics` on it. The table has one row for each distance and classifier. When the run's own
  threshold was exact Otsu, the `fwed`–`otsu` row reproduces its `tau` and labels exactly. A second
  call does not overwrite the first directory.
- **Real text, not committed.** A run of the command on the F-16 pilot's saved rewrites, read by
  hand before it is used on the run of record.

## 10. Not in scope

- Any new model call.
- Burrows's Delta with z-scores over the whole corpus. It would need statistics of the corpus rather
  than of the chunk pair; it can be added later as one more registered distance.
- Combining classifiers, and the purification loop (M17).
- Choosing the final method. That is the supervisors' call, informed by this table.
