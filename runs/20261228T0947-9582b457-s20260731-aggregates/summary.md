# Other aggregates of the chunk deltas, and the check by scene

Run `20261228T0947-9582b457-s20260731-aggregates`, against baseline `20261216T1757-ff6f0132-s20260731-full`. Computed from the baseline's saved chunk deltas; no model is called. `docs/designs/aggregates-and-scenes.md`.

**The mean is the method.** The other rows show what the same deltas say under another aggregate. None of them is used to choose one: choosing an aggregate because it gains a consensus case would use the labels that success metric 3 tests. `consensus` is out of 5.

Each aggregate is taken over a creation's chunks in one run, averaged over the runs as Step 5 does, and thresholded by exact Otsu. `share_above` is the share of a creation's chunks above that run's chunk-level threshold. `label_changes` counts the creations whose label differs between runs when each run is thresholded on its own values, and `label_changes_judged` the same outside the exempt set of Stage 2.

| aggregate | tau | n_suspicious | consensus | kappa | apocryphal_auc | separability | label_changes | label_changes_judged | noise_above_tau |
|---|---|---|---|---|---|---|---|---|---|
| mean | 0.0487 | 9 | 1 | 0.1347 | 0.9032 | 0.7405 | 5 | 4 | 2 |
| median | 0.0379 | 10 | 1 | 0.0995 | 0.9392 | 0.7448 | 5 | 3 | 2 |
| q75 | 0.0666 | 10 | 2 | 0.2054 | 0.9212 | 0.7350 | 9 | 8 | 2 |
| q90 | 0.0994 | 9 | 1 | 0.1347 | 0.8761 | 0.6941 | 14 | 11 | 2 |
| share_above | 0.2569 | 10 | 2 | 0.2054 | 0.9009 | 0.7410 | 3 | 2 | 2 |

## The check by scene

Inside a co-written play, the chunks of the scenes given to the co-author against the chunks of the other scenes. A chunk counts for an author when enough of its words stand in his scenes; `n_neither` counts the rest. `p_value` is the two-sided Mann-Whitney test, which treats chunks as independent and is therefore too small. `shift_share` is the share of positions, when the author labels are moved along the play, at which the difference of the two means is at least the observed one: a large share means a difference of this size is common for labels in this pattern. `runs_co_author_higher` counts the runs in which, alone, the co-author's mean is the higher.

| creation_id | n_main | mean_main | n_co_author | mean_co_author | n_neither | p_value | shift_share | runs_co_author_higher |
|---|---|---|---|---|---|---|---|---|
| king_henry_viii | 21 | 0.0534 | 32 | 0.0476 | 11 | 0.5545 | 0.6719 | 0 |
| the_life_of_timon_of_athens | 31 | 0.0306 | 16 | 0.0389 | 2 | 0.0068 | 0.7551 | 3 |
