# Changes to the committed copy

One field differs from the sweep directory as it was written: `sweep_dir` in `sensitivity.json` held the
absolute path of the checkout the sweep ran in, and holds the path relative to the repository here.
Every other file is as written, with line endings normalised by `.gitattributes`. The five runs of the
sweep are the directories ending `-P200` to `-P600`; only their scores, threshold, noise diagnostics,
manifest, configuration snapshot and code version are committed. Their call ledgers, rewrites and
chunk deltas stay with the saved answers outside the repository.
