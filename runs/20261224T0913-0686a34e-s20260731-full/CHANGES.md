# Changes to the committed copy

One line differs from the run's directory as it was written: `llm.cache_dir` in `config.snapshot.yaml` held the
absolute path of the cache folder on the computer the run was made on, and holds `cache` here and in the
release. It says where the saved answers were kept; it is not a parameter of the method and changes no score.

The run id (`0686a34e`) was computed over the configuration as written, so the committed file hashes to `b2ae73a0`
(`docs/RESULTS.md` F-26). Every other file is as written, with line endings normalised by `.gitattributes`.
