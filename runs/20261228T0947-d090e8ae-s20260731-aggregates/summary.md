# Other aggregates of the chunk deltas, and the check by scene

Run `20261228T0947-d090e8ae-s20260731-aggregates`, against baseline `20261223T2019-1b9c7c3b-s20260731-full`. Computed from the baseline's saved chunk deltas; no model is called. `docs/designs/aggregates-and-scenes.md`.

**The mean is the method.** The other rows show what the same deltas say under another aggregate. None of them is used to choose one: choosing an aggregate because it gains a consensus case would use the labels that success metric 3 tests. `consensus` is out of 5.

Each aggregate is taken over a creation's chunks in one run, averaged over the runs as Step 5 does, and thresholded by exact Otsu. `share_above` is the share of a creation's chunks above that run's chunk-level threshold. `label_changes` counts the creations whose label differs between runs when each run is thresholded on its own values, and `label_changes_judged` the same outside the exempt set of Stage 2.

| aggregate | tau | n_suspicious | consensus | kappa | apocryphal_auc | separability | label_changes | label_changes_judged | noise_above_tau |
|---|---|---|---|---|---|---|---|---|---|
| mean | 0.0484 | 12 | 1 | 0.2368 | 0.8964 | 0.6943 | 13 | 11 | 8 |
| median | 0.0386 | 11 | 2 | 0.1695 | 0.9234 | 0.6952 | 11 | 8 | 7 |
| q75 | 0.0644 | 11 | 2 | 0.1695 | 0.9054 | 0.7107 | 15 | 12 | 8 |
| q90 | 0.0986 | 9 | 0 | 0.2428 | 0.8851 | 0.6760 | 24 | 20 | 7 |
| share_above | 0.2490 | 7 | 0 | 0.2097 | 0.8761 | 0.7157 | 20 | 17 | 5 |

## The check by scene

Inside a co-written play, the chunks of the scenes given to the co-author against the chunks of the other scenes. A chunk counts for an author when enough of its words stand in his scenes; `n_neither` counts the rest. `p_value` is the two-sided Mann-Whitney test, which treats chunks as independent and is therefore too small. `shift_share` is the share of positions, when the author labels are moved along the play, at which the difference of the two means is at least the observed one: a large share means a difference of this size is common for labels in this pattern. `runs_co_author_higher` counts the runs in which, alone, the co-author's mean is the higher.

| creation_id | n_main | mean_main | n_co_author | mean_co_author | n_neither | p_value | shift_share | runs_co_author_higher |
|---|---|---|---|---|---|---|---|---|
| king_henry_viii | 10 | 0.0524 | 14 | 0.0456 | 8 | 0.4642 | 0.5312 | 4 |
| the_life_of_timon_of_athens | 16 | 0.0264 | 7 | 0.0477 | 2 | 0.0225 | 0.2000 | 9 |
