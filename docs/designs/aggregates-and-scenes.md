# Other aggregates of the chunk deltas, and the check by scene

Design for issue #85, points 6 and 7, as agreed there on 2026-12-23 and 2026-12-24.

## 1. Why

`docs/RESULTS.md` (F-21), Q26 and the book quote two analyses of the run of record that were made with
scripts outside the repository: the five aggregates of a creation's chunk deltas (#85), and the
comparison of the co-author's scenes with the rest inside two plays (#85, the rule of F-15). A number
in the book should come from a command and cite a run id. This experiment is that command.

It changes nothing in the method. The mean stays Step 5, and success metric 3 stays the one measured
on the mean. Both analyses are diagnostics beside the scores.

It makes **no model call** and needs no archive: it reads only files that are committed with a run.

## 2. Input

One finished run, the baseline, given by its run id, and the configuration that run was made with.
From the baseline's directory:

- `scores.csv`: the corpus creations and their scores;
- `deltas/run_<i>.csv` for `i = 1..M`: every chunk's delta and status;
- `manifest.json`: the noise text of each run;
- `config.snapshot.yaml`: checked against the current configuration, as every check does.

From the repository: the corpus texts, `data/consensus_cases.yaml`, `data/prior_findings.yaml`, the
`apocryphal` marks of `data/corpus_sources.yaml`, and the new `data/scene_attribution.yaml`
(section 4).

Only chunks with status `ok` are used, as in the run. The deltas are saved to six decimals, so a
score recomputed from them can differ from `scores.csv` in the seventh.

## 3. The aggregates

For each run `i`, the **chunk threshold** `t_i` is exact Otsu on all `ok` chunk deltas of the corpus
creations in that run. The noise text is left out of it.

| Name | A creation's value in run `i` |
|---|---|
| `mean` | the mean of its chunk deltas: the method |
| `median` | their median |
| `q75` | their 0.75 quantile, by linear interpolation |
| `q90` | their 0.90 quantile, by linear interpolation |
| `share_above` | the share of its chunks whose delta is above `t_i` |

The five were fixed in #84 before any result was read. The quantile levels are configuration keys,
and a quantile aggregate is named from its level (`q75` for 0.75). A level must be a whole percent,
so a changed level is never reported under another level's name.

For each aggregate, a creation's score is the mean of its values over the `M` runs, as Step 5 does. A
creation with no `ok` chunk in some run has no score under any aggregate and is listed as unscored.
`tau` is exact Otsu on the corpus scores, and a score above `tau` is suspicious.

Reported for each aggregate:

| Column | Meaning |
|---|---|
| `tau`, `n_suspicious`, `suspicious` | the threshold and the creations above it |
| `consensus` | how many consensus cases are suspicious (`reporting.report.consensus_agreement`) |
| `kappa` | agreement with the prior study (`reporting.report.prior_agreement`) |
| `apocryphal_auc` | the probability that an apocryphal creation scores above another one: the Mann-Whitney statistic over the number of pairs |
| `separability` | Otsu's ratio of between-class to total variance on the scores |
| `label_changes` | corpus creations whose label differs between runs, each run thresholded on its own values |
| `label_changes_judged` | the same, outside `experiment.sensitivity.exempt` |
| `noise_above_tau` | noise texts whose value in their run is above that run's own threshold |
| `unscored` | corpus creations with no score, which are left out of the threshold |

Also written: every creation's score and rank under each aggregate. Equal scores are ranked in the
order of their ids.

**A check on itself.** The `mean` row must give the baseline's own result: every score within 1e-6 of
`scores.csv` and the same suspicious creations. If it does not, the command stops with an error and
writes nothing, because the other four rows would then describe something other than the run.

## 4. The check by scene

`data/scene_attribution.yaml` names, for a co-written play, the scenes that the cited scholarship
gives to the co-author and the scenes left out because both wrote them. Every other scene counts for
the corpus's author. The file is read by this experiment only, never by the pipeline, like
`data/consensus_cases.yaml`. Author names appear in it and nowhere in `src/` (R1).

```yaml
plays:
  - id: king_henry_viii
    co_author: "John Fletcher"
    co_author_scenes: ["1.3", "1.4", "2.1", "2.2", "3.1", "4.1", "4.2", "5.2", "5.3", "5.4", "5.5"]
    left_out: ["3.2"]
    citation: "Spedding, J. (1850). ..."
  - id: the_life_of_timon_of_athens
    co_author: "Thomas Middleton"
    co_author_scenes: ["1.2", "3.1", "3.2", "3.3", "3.4", "3.5", "3.6"]
    left_out: []
    citation: "Jowett, J. (Ed.) (2004). ..."
```

This is the division F-15 and F-16 used.

1. **Scenes.** A scene starts at a line that begins with `SCENE <number>`, with or without
   `ACT <number>.` before it; numbers may be Roman or Arabic, and the act carries over from the last
   line that named one. Words before the first heading belong to no scene, and a text with no such
   heading has no scene at all. A scene named in the file and not found in the text is an error.
   In the file a scene is written in quotes: unquoted, `3.10` would be read as the number 3.1.
2. **Chunks.** The play is cut again by `chunking.chunk_text` with the baseline's `P` and
   `min_chunks`, which gives each chunk's word range. A play is left out of the check, with a line
   in the summary, when the baseline's corpus does not hold it, when its text no longer gives the
   number of chunks the run recorded in `scores.csv`, or when the run wrote it out more than once:
   a chunk at a seam has no single place in the play.
3. **A chunk's author.** `co_author` when at least `scene_min_share` (0.75) of its words stand in the
   co-author's scenes; the corpus's author when at least that share stand in the other scenes that are
   not left out; otherwise neither.
4. **A chunk's value** is the mean of its `ok` deltas over the runs.
5. **Reported for each play:** the number of chunks and the mean value for each of the two authors,
   the number of chunks that count for neither, the two-sided Mann-Whitney p-value between the two
   groups, and in how many of the `M` runs, taken alone, the co-author's mean is the higher. The
   p-value is `scipy`'s default: exact when a group has at most 8 chunks and no value is shared,
   otherwise the normal approximation with a continuity correction. A play in which one author has
   no chunk gets the counts and no test.
6. **The shift check.** Neighbouring chunks are not independent, so the p-value is too small. The
   sequence of author labels is moved along the play by `k = 0 .. n-1` chunks, wrapping round, and
   the absolute difference between the two group means is computed for each position. Reported: the
   share of the `n` positions, the observed one included, where it is at least the observed
   difference. A large share means that a difference of this size is common for labels in this
   pattern, whoever wrote the scenes.

## 5. Command and output

```bash
python -m mmlsa experiment aggregates --config configs/full.yaml --baseline <RUN_ID>
```

with the same `--set` options as the baseline run. No call, so no `--yes`. It writes a new run
directory, `<timestamp>-<hash>-s<seed>-aggregates`:

| File | Content |
|---|---|
| `aggregates.csv` | one row per aggregate, the columns of section 3 |
| `scores.csv` | one row per corpus creation: its score and rank under each aggregate |
| `scenes.csv` | one row per play, the values of section 4 |
| `scene_chunks.csv` | one row per chunk of each play: word range, share in the co-author's scenes, author, value |
| `summary.md` | both tables and how to read them |
| `manifest.json`, `config.snapshot.yaml`, `code_version.json` | as every experiment writes them |

Configuration, under `experiment.aggregates`: `quantiles: [0.75, 0.90]`,
`scene_attribution: data/scene_attribution.yaml`, `scene_min_share: 0.75`.

## 6. What it must reproduce

The command is accepted when it gives the published numbers again:

| Baseline | Published | Where |
|---|---|---|
| `20261216T1757-ff6f0132-s20260731-full` | the table of five aggregates and the ranks of the five consensus cases | #85 |
| the same | King Henry VIII 0.0534 (21 chunks) against 0.0476 (32), p = 0.55; Timon of Athens 0.0306 (31) against 0.0389 (16), p = 0.007; shift check 76 percent for Timon of Athens | #85, comment of 2026-12-24 |
| `20261223T2019-1b9c7c3b-s20260731-full` | King Henry VIII 0.0524 (10) against 0.0456 (14), p = 0.46; Timon of Athens 0.0264 (16) against 0.0477 (7), p = 0.022; shift check 20 percent | the same comment |

One digit differs from what was published. The comment gives King Henry VIII's p-value at 400 words
as 0.56. `scipy`'s default gives 0.5545 here and its exact method 0.5577. The default is the one that
gives the other three published p-values, where the exact method gives 0.47 and 0.006 for two of
them, so the command reports 0.55. The published 0.56 came from the default too: the first script
printed 0.555, and that was rounded a second time (the review of #114). Nothing rests on it: the
difference is far from significant either way.

Both result directories are committed, and F-21, Q26 and #85 then cite them.

## 7. Tests

- Each aggregate on hand-made deltas with exact expected values, including the interpolated
  quantiles and a delta exactly on the chunk threshold.
- The self-check: a `scores.csv` that the deltas do not reproduce stops the command.
- An unscored creation; a noise text above and below its run's threshold.
- Scene headings in both printed forms, the act carried over, words before the first heading.
- The three-quarters rule on both sides of the boundary, and a left-out scene.
- A scene named in the file and missing from the text; a play written out more than once.
- The shift check on a sequence short enough to count by hand.
- The command end to end on the mini corpus, with a scene file of its own.
- No author name in `src/` (the existing test).

## 8. Not in scope

- Any change to Step 5 or to how success metric 3 is judged.
- The 20 runs at 800 words: the command runs on them as on any baseline, but their numbers are new
  and are not part of this change.
- The book and the notebook. The book's sentence cites #85; it gets the run id once #111 is merged.
- Scene maps for other plays.
