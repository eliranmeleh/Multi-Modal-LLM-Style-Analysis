# Distance and classifier comparison (M16, E7)

Run `20261230T1338-2b2604a2-s20260731-metrics`, against baseline `20261224T0913-0686a34e-s20260731-full`. The baseline's saved rewrites are rescored; no model is called. `docs/designs/M16-distance-and-classifier-comparison.md`.

**Winner: `signal` with `otsu`**: consensus 3 of 5, separability 0.7387, unstable 18.

The winner is chosen by consensus, which uses the known consensus cases, so the winner's success metric 3 is not an independent test. Success metric 3 remains the one measured on `fwed` with `otsu`: 1 of 5.

Sorted by consensus (highest first), then separability (highest first), then unstable (fewest first). Kappa is reported but never used to sort. Separability is Otsu's ratio on a distance's scores, so it is the same for every classifier of one distance and does not compare classifiers: among rows with the same consensus the rule picks the distance first, and `unstable` then picks the classifier.

`isolation_forest_fixed` is told in advance what share to flag, so its `n_suspicious` cannot be compared with the others', and it is never named the winner. `n_flagged` is how many scores above the median the Isolation Forest itself flagged. `monotone` is False where it left a score above `tau` unflagged, and `n_suspicious` is then larger than `n_flagged`.

| distance | classifier | tau | n_suspicious | consensus | kappa | separability | unstable | noise_above_tau | n_flagged | monotone | error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| signal | otsu | 0.0284 | 22 | 3 | 0.1925 | 0.7387 | 18 | 16 |  |  |  |
| signal | kmedoids | 0.0284 | 22 | 3 | 0.1925 | 0.7387 | 19 | 16 |  |  |  |
| signal | gmm | 0.0291 | 22 | 3 | 0.1925 | 0.7387 | 20 | 14 |  |  |  |
| fw_freq_manhattan | kmedoids | 0.0300 | 28 | 2 | 0.0331 | 0.6531 | 20 | 16 |  |  |  |
| signal | isolation_forest | 0.0315 | 14 | 1 | 0.0699 | 0.7387 | 18 | 11 | 12 | False |  |
| signal | isolation_forest_fixed | 0.0315 | 14 | 1 | 0.0699 | 0.7387 | 19 | 11 | 11 | False |  |
| fwed | otsu | 0.0533 | 12 | 1 | 0.2368 | 0.6847 | 19 | 14 |  |  |  |
| fwed | kmedoids | 0.0533 | 12 | 1 | 0.2368 | 0.6847 | 23 | 14 |  |  |  |
| fwed | gmm | 0.0554 | 12 | 1 | 0.2368 | 0.6847 | 24 | 14 |  |  |  |
| fw_freq_manhattan | isolation_forest | 0.0437 | 11 | 1 | 0.1695 | 0.6531 | 13 | 14 | 11 | True |  |
| fw_freq_manhattan | isolation_forest_fixed | 0.0437 | 11 | 1 | 0.1695 | 0.6531 | 15 | 14 | 10 | False |  |
| fw_freq_manhattan | otsu | 0.0437 | 11 | 1 | 0.1695 | 0.6531 | 19 | 14 |  |  |  |
| combined | isolation_forest_fixed | 0.4463 | 11 | 1 | 0.0657 | 0.6514 | 16 | 12 | 11 | True |  |
| combined | isolation_forest | 0.4463 | 11 | 1 | 0.0657 | 0.6514 | 17 | 12 | 11 | True |  |
| combined | otsu | 0.4463 | 11 | 1 | 0.0657 | 0.6514 | 19 | 12 |  |  |  |
| combined | kmedoids | 0.3403 | 21 | 1 | 0.1358 | 0.6514 | 26 | 16 |  |  |  |
| fw_freq_cosine | otsu | 0.0181 | 17 | 1 | -0.0189 | 0.6395 | 21 | 11 |  |  |  |
| fw_freq_cosine | kmedoids | 0.0124 | 29 | 1 | -0.0669 | 0.6395 | 23 | 14 |  |  |  |
| fw_freq_cosine | gmm | 0.0198 | 14 | 1 | 0.0699 | 0.6395 | 29 | 10 |  |  |  |
| fwed | isolation_forest | 0.0581 | 9 | 0 | 0.1347 | 0.6847 | 17 | 14 | 9 | True |  |
| fwed | isolation_forest_fixed | 0.0592 | 8 | 0 | 0.1714 | 0.6847 | 18 | 12 | 8 | True |  |
| fw_freq_manhattan | gmm | 0.0493 | 8 | 0 | 0.1714 | 0.6531 | 25 | 12 |  |  |  |
| combined | gmm | 0.5212 | 7 | 0 | 0.2097 | 0.6514 | 28 | 11 |  |  |  |
| fw_freq_cosine | isolation_forest | 0.0269 | 6 | 0 | 0.3651 | 0.6395 | 17 | 9 | 6 | True |  |
| fw_freq_cosine | isolation_forest_fixed | 0.0254 | 7 | 0 | 0.3226 | 0.6395 | 21 | 9 | 7 | True |  |
