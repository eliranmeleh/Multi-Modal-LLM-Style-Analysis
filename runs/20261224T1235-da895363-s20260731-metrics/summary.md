# Distance and classifier comparison (M16, E7)

Run `20261224T1235-da895363-s20260731-metrics`, against baseline `20261216T1757-ff6f0132-s20260731-full`. The baseline's saved rewrites are rescored; no model is called. `docs/designs/M16-distance-and-classifier-comparison.md`.

**Winner: `fw_freq_manhattan` with `isolation_forest`**: consensus 2 of 5, separability 0.7419, unstable 3.

The winner is chosen by consensus, which uses the known consensus cases, so the winner's success metric 3 is not an independent test. Success metric 3 remains the one measured on `fwed` with `otsu`: 1 of 5.

Sorted by consensus (highest first), then separability (highest first), then unstable (fewest first). Kappa is reported but never used to sort. Separability is Otsu's ratio on a distance's scores, so it is the same for every classifier of one distance and does not compare classifiers: among rows with the same consensus the rule picks the distance first, and `unstable` then picks the classifier.

`isolation_forest_fixed` is told in advance what share to flag, so its `n_suspicious` cannot be compared with the others', and it is never named the winner. `n_flagged` is how many scores above the median the Isolation Forest itself flagged. `monotone` is False where it left a score above `tau` unflagged, and `n_suspicious` is then larger than `n_flagged`.

| distance | classifier | tau | n_suspicious | consensus | kappa | separability | unstable | noise_above_tau | n_flagged | monotone | error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fw_freq_manhattan | isolation_forest | 0.0367 | 11 | 2 | 0.1695 | 0.7419 | 3 | 2 | 11 | True |  |
| fw_freq_manhattan | isolation_forest_fixed | 0.0367 | 11 | 2 | 0.1695 | 0.7419 | 5 | 2 | 11 | True |  |
| fwed | isolation_forest_fixed | 0.0363 | 18 | 2 | 0.2266 | 0.7405 | 9 | 2 | 12 | False |  |
| fw_freq_cosine | kmedoids | 0.0098 | 30 | 2 | 0.0613 | 0.6724 | 17 | 2 |  |  |  |
| fw_freq_manhattan | gmm | 0.0434 | 9 | 1 | 0.1347 | 0.7419 | 1 | 2 |  |  |  |
| fw_freq_manhattan | otsu | 0.0420 | 9 | 1 | 0.1347 | 0.7419 | 4 | 2 |  |  |  |
| fw_freq_manhattan | kmedoids | 0.0420 | 9 | 1 | 0.1347 | 0.7419 | 13 | 2 |  |  |  |
| combined | gmm | 0.5288 | 9 | 1 | 0.1347 | 0.7415 | 2 | 2 |  |  |  |
| combined | otsu | 0.5105 | 9 | 1 | 0.1347 | 0.7415 | 4 | 2 |  |  |  |
| combined | isolation_forest | 0.4311 | 11 | 1 | 0.0657 | 0.7415 | 6 | 2 | 11 | True |  |
| combined | isolation_forest_fixed | 0.4311 | 11 | 1 | 0.0657 | 0.7415 | 6 | 2 | 11 | True |  |
| combined | kmedoids | 0.5105 | 9 | 1 | 0.1347 | 0.7415 | 21 | 2 |  |  |  |
| fwed | otsu | 0.0487 | 9 | 1 | 0.1347 | 0.7405 | 4 | 2 |  |  |  |
| fwed | kmedoids | 0.0487 | 9 | 1 | 0.1347 | 0.7405 | 5 | 2 |  |  |  |
| fwed | isolation_forest | 0.0453 | 10 | 1 | 0.0995 | 0.7405 | 7 | 2 | 10 | True |  |
| fwed | gmm | 0.0503 | 9 | 1 | 0.1347 | 0.7405 | 8 | 2 |  |  |  |
| signal | isolation_forest_fixed | 0.0273 | 19 | 1 | 0.1058 | 0.7171 | 8 | 2 | 10 | False |  |
| signal | otsu | 0.0273 | 19 | 1 | 0.1058 | 0.7171 | 9 | 2 |  |  |  |
| signal | gmm | 0.0282 | 18 | 1 | 0.0446 | 0.7171 | 9 | 2 |  |  |  |
| signal | kmedoids | 0.0273 | 19 | 1 | 0.1058 | 0.7171 | 11 | 2 |  |  |  |
| signal | isolation_forest | 0.0273 | 19 | 1 | 0.1058 | 0.7171 | 12 | 2 | 10 | False |  |
| fw_freq_cosine | isolation_forest | 0.0155 | 14 | 1 | 0.0699 | 0.6724 | 6 | 2 | 10 | False |  |
| fw_freq_cosine | otsu | 0.0174 | 13 | 1 | 0.1018 | 0.6724 | 7 | 2 |  |  |  |
| fw_freq_cosine | isolation_forest_fixed | 0.0155 | 14 | 1 | 0.0699 | 0.6724 | 7 | 2 | 10 | False |  |
| fw_freq_cosine | gmm | 0.0241 | 6 | 0 | 0.2497 | 0.6724 | 5 | 1 |  |  |  |
