# Another extraction prompt: the plan of a test

Design for issue #120, written on 2026-12-30, before any call. **Not approved and not run.** It needs
Prof. Volkovich's answer to agenda item X, the agreement of both of us on section 4, and a yes to the
price in section 6.

## 1. Why

The profile hardly speaks about what the distance counts. FWED compares function words, and run 1's
profile of the twenty runs describes the English of the period, the verse and the stage directions.
A profile that says which small words the creations prefer could leave less to change in a text of
the same author and more in a foreign one. It may also change nothing.

`P`, `M`, the distance, the classifier and the aggregate have been varied (F-04, F-24 to F-26, F-30,
Q26). The prompts have not.

## 2. What changes

Only `profile_extract`. The merge prompt, the JSON suffix with its six keys and the rewrite prompt stay.

```
Analyze the writing style that the following creations share.
Describe only habits that hold in all of the creations below, whatever their subject, their speakers
or their form. Leave out what appears in only some of them.
Describe quantitative patterns you observe in:
- Word choice and vocabulary preferences, above all the small grammatical words (articles,
  prepositions, conjunctions, auxiliary verbs): where two of them could do the same work, which one
  is preferred, and how often
- Pronoun usage patterns
- Verb forms and conjugations
- Sentence structure and length
- Punctuation habits
- Any other distinctive linguistic features
Be specific and quantitative where possible.

$creations
```

- It names no author, period or genre, and asks for nothing that is not in the texts (R1, #112).
- "Hold in all of the creations below" is also the single profile that Q15 asks about.
- **The rewrite prompt stays,** against the first idea on #112. A line that keeps `you` or `thou` would
  lower the correlation of F-29 by itself, and joining those forms gives no gain (F-29). With one
  change, a result has one cause.

## 3. What is run

Setting: `configs/full.yaml` with `chunking.P=800`, `chunking.min_chunks=20`, the setting of F-26.

| | Old prompt | New prompt |
|---|---|---|
| Runs | 2, 3, 4 and 5 of `20261224T0913-0686a34e-s20260731-full` | the same four: same packing, same foreign text in the profile |
| Profiles | the saved ones | 4 new, 22 calls each |
| The 49 | the saved deltas | 12 chunks of each |
| The 29 texts of `data/noise_pool` | 12 chunks of each | 12 chunks of each |

The 12 chunks lie at even distances from the first to the last, the same in both arms. The foreign text inside a run's
profile is left out of that run. Run 1 is not used, because its profile holds no foreign text (F-31).

## 4. What counts as better

Fixed here, before the first call. Nothing about who wrote the 49 is used.

- **The measure,** one number per run: how often a foreign text scores above one of the 49, a tie counting half.
- **Better means both:**
  1. the mean of the four new runs is above that of the four old ones, with p at most 0.05 in the exact one-sided
     permutation test over the 70 ways to split eight runs;
  2. the foreign texts above their own run's `tau`, over the four runs, are not fewer than with the old prompt.
- **The run does not count** if more than 2 percent of the chunks fail (`rewrite.max_failed_fraction`) or the profile source
  check stops it.
- **Reported, and deciding nothing:** separability, the number of the 49 above `tau`, the correlation of F-29.
- **If it is better:** one full run with the new prompt, and one last test on the eight held-out texts and the five
  consensus cases, with its own price and its own yes.
- **If it is not better:** the result is written down and the prompts stay. No second wording is tried on the same texts.

**Why the run is the unit.** A test over texts finds a change between runs with the same prompts 32 percent of the time (F-31).

**What it can find.** With the twelve highest creations as a stand-in for the foreign texts, a gain of 0.05 is found in about nine
of ten tries, and one of 0.03 in about half. Today's value is 0.81, over the 19 foreign texts that have been scored.

**Prediction.** No clear gain.

## 5. Limits

- The pool is known to be foreign, so this is a choice made with known texts. The book has to say so if the prompt is adopted.
- The pool holds mostly plays of the same time. A gain there need not hold for other foreign texts.
- Four runs per arm say little about a small gain.

## 6. Calls and price

Counted with the project's chunker and the packing of the saved runs, at the tokens per call of the twenty runs:

| Chunks per text | New rewrites | Old rewrites | Profile calls | Calls | Price |
|---|---|---|---|---|---|
| **12** | 3,744 | 1,344 | 88 | 5,176 | **about $13.30** |
| 8 | 2,496 | 896 | 88 | 3,480 | about $9.50 |

With 8 chunks a gain of 0.05 is found in about six of ten tries, so 12 is proposed. Retries are not counted; there were 17
in the 29,674 rewrites of the twenty runs.

## 7. What has to be written first

A setting that names the extraction template, with today's template as its default and a new template file, so that every
recorded run keeps its prompts and its cache keys; the sampling of section 3; and tests, with the new template in the
neutrality test. None of it is written before the answer.
