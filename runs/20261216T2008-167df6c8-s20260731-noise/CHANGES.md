# Changes to the committed copy

One field differs from the check's directory as it was written: `run_dir` in `noise.json` held the
absolute path of the checkout the check ran in, and holds the path relative to the repository here.
Every other file is as written, with line endings normalised by `.gitattributes`. The two runs it
compares are `runs/20261216T1757-ff6f0132-s20260731-full` (with noise) and
`runs/20261216T1943-8a6766d3-s20260731-full` (without); of the second, the scores, threshold, noise
diagnostics, chunk deltas, profiles, figures, manifest, configuration snapshot and code version are
committed. Its call ledger, chunks and rewrites stay with the saved answers outside the repository.
