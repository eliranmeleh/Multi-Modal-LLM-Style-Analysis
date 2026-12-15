# M16 / E7: comparing style distances and classifiers on recorded rewrites

Design for issue #59. Status: draft, for review by both of us before any code is written.

## 1. Why

Book A (section 4.6.3) and `docs/SPEC.md` present FWED and Otsu as one option among several:
"one of a family" of distances (S6), and "one illustrated option, not the committed classifier" (S7).
Phase B is to "compare them empirically and report which separates best" (`docs/PLAN.md` M16). The
project's title, Multi-Modal, refers to this family of views of style.

The comparison makes **no model call**. A finished run already holds every chunk and every rewrite,
so each distance is computed on the same texts, and each classifier is applied to the same scores.

## 2. Input

One finished run, the baseline, given by its run id. From its directory the experiment reads:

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
| `fw_freq_manhattan` | `0.5 * sum over w in FW of |f_c(w) - f_r(w)|`, where `f_x(w)` is `w`'s share of `x`'s function words. This is the total-variation distance, which lies in `[0, 1]`. It is related to Burrows's Delta, but it uses no z-scores over the corpus. |
| `signal` | Our own definition, recorded as such (#59 point 1). Cut the tokens of `x` into consecutive windows of `w` tokens, with `signal.window: 20` by default, the last window possibly shorter. Each window gives one number, the share of its tokens that are function words, so `x` becomes the sequence `s(x)`. The distance is the dynamic-time-warping cost between `s(c)` and `s(r)`, with cost `|a - b|` per step, divided by the length of the warping path. A text with one window is a sequence of one value. |

The two frequency distances ignore word order. `signal` measures how function words are spread along
the passage, its rhythm. FWED measures which words changed and where.

**Combination.** For each distance, its 49 per-creation scores are min–max normalized to `[0, 1]`
over the creations of the run. The combined score of a creation is the mean of its normalized scores.
It is computed per creation, not per chunk, because the distances have different scales.

The three new distances are registered in `distance/registry.py`. A normal run can then select
any of them with `distance.name` too, and nothing in the pipeline changes.

## 4. From chunks to creations

For every distance, Step 5 is applied exactly as in the run (`pipeline/score.py`: `aggregate_run`, then
`aggregate_creation`): the mean over a creation's chunks in each run, then the mean over the `M` runs.
The noise creations are scored but kept out of every threshold, as in the run.

## 5. The classifiers

Each classifier takes the 49 final scores of one distance and returns `tau`. A score above `tau` is
suspicious.

| Name | Definition |
|---|---|
| `otsu` | Exists (`otsu_exact`). |
| `gmm` | Exists (`gmm_2`), the fallback named in S7. |
| `kmedoids` | Two clusters, solved exactly. Sort the scores. For every split into a lower and an upper group, the cost is the sum of absolute deviations of each group from its median. Take the split with the lowest cost, and set `tau` at the middle of its gap. No new dependency is needed. |
| `isolation_forest` | `sklearn.ensemble.IsolationForest(contamination=c, random_state=seed)` on the scores. Only an outlier above the median is suspicious; an unusually low score is not. `c = experiment.metrics.contamination`, default 0.3: Book A expects about 30 per cent of the corpus to be suspicious. This is a parameter the method does not otherwise have, and the report says so. |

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
  working pipeline places them above.

## 7. Choosing the best

Open in #59, point 2. It is decided before any result is read. The table is sorted by option (a)
in every case: first `consensus`, then `separability`, then fewest `unstable`. `kappa` is reported
but never used to sort. Only under option (a) does the summary also name a winner.

## 8. Command and output

```bash
python -m mmlsa experiment metrics --config configs/full.yaml --baseline <RUN_ID>
```

The command makes no call and needs no key, so it has no `--yes`. It writes a new run directory,
`runs/<RUN_ID>-metrics-<config hash>/`, which is never overwritten (R9):

- `comparison.csv`: the rows of section 6;
- `scores.csv`: each creation's final score under every distance, including the combined one;
- `summary.md`: the sorted table and how to read it;
- `config.snapshot.yaml` and `manifest.json`, as in every run.

**Config** (`configs/default.yaml`, under `experiment.metrics`): `distances` (default all five,
combined included), `classifiers` (default all four), `signal_window: 20`, `contamination: 0.3`.

## 9. Tests

- **Unit, exact values.** For each new distance, two or three hand-computed examples. For instance,
  `c = "the cat and the dog"` against `r = "a cat and a dog"` under each distance. Also the
  degenerate cases: both empty, one empty.
- **Unit, properties** (hypothesis): identity, symmetry and range for every distance, over random
  token sequences drawn from the function-word list and from other words.
- **Unit, classifiers.** `kmedoids` on small arrays whose best split is known; `isolation_forest`
  gives the same `tau` twice for the same seed, and never marks a low outlier as suspicious.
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
